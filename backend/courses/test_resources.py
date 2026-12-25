"""Session files (lesson resources) that students download during a lesson."""
import shutil
import tempfile
import time
from unittest.mock import patch

from django.core import signing
from django.core.files.uploadedfile import SimpleUploadedFile
from django.test import override_settings
from django.urls import reverse
from rest_framework.test import APIClient, APITestCase

from accounts.models import User
from edumind.storage import CloudinaryPrivateStorage, PrivateFileSystemStorage

from .models import Course, Enrollment, Lesson, LessonResource, Module

PDF = b"%PDF-1.7\n1 0 obj<<>>endobj\ntrailer<<>>\n%%EOF\n"
DOCX = b"PK\x03\x04" + b"\x00" * 60


def upload(name="Week 1 slides.pdf", data=PDF, content_type="application/pdf"):
    return SimpleUploadedFile(name, data, content_type=content_type)


class LessonResourceTests(APITestCase):
    def setUp(self):
        self.private_dir = tempfile.mkdtemp()
        override = override_settings(PRIVATE_MEDIA_ROOT=self.private_dir)
        override.enable()
        self.addCleanup(override.disable)
        self.addCleanup(shutil.rmtree, self.private_dir, ignore_errors=True)

        self.tutor = User.objects.create_user(email="t@example.com", password="x", role="tutor")
        self.other_tutor = User.objects.create_user(email="t2@example.com", password="x", role="tutor")
        self.admin = User.objects.create_user(email="a@example.com", password="x", role="admin")
        self.student = User.objects.create_user(email="s@example.com", password="x", email_verified=True)
        self.outsider = User.objects.create_user(email="o@example.com", password="x", email_verified=True)
        self.course = Course.objects.create(title="Algebra", instructor=self.tutor, status="published", price=20)
        module = Module.objects.create(course=self.course, title="Week 1")
        self.lesson = Lesson.objects.create(module=module, title="Linear equations", video_url="https://www.youtube.com/watch?v=dQw4w9WgXcQ")
        Enrollment.objects.create(student=self.student, course=self.course)

    def add_file(self, user=None, **kwargs):
        self.client.force_authenticate(user or self.tutor)
        return self.client.post(reverse("lesson-resource-list"), {"lesson": self.lesson.id, "file": upload(**kwargs)}, format="multipart")

    # --- uploading -------------------------------------------------------------------
    def test_course_owner_uploads_a_session_file(self):
        res = self.add_file()
        self.assertEqual(res.status_code, 201, res.data)
        self.assertEqual(res.data["title"], "Week 1 slides")
        self.assertEqual(res.data["file_name"], "Week 1 slides.pdf")
        self.assertEqual(res.data["file_size"], len(PDF))
        self.assertEqual(res.data["extension"], "pdf")
        self.assertNotIn("file", res.data)  # no storage path or URL is ever returned
        resource = LessonResource.objects.get()
        self.assertEqual(resource.uploaded_by, self.tutor)
        self.assertEqual(resource.content_type, "application/pdf")
        self.assertTrue(resource.file.name.startswith(f"lesson_resources/{self.lesson.id}/week-1-slides-"))

    def test_only_the_owner_or_an_admin_can_upload(self):
        self.assertEqual(self.add_file(self.student).status_code, 403)
        self.assertEqual(self.add_file(self.other_tutor).status_code, 403)
        self.assertEqual(self.add_file(self.admin).status_code, 201)

    def test_rejects_disallowed_types_spoofed_contents_and_large_files(self):
        res = self.add_file(name="setup.exe", data=b"MZ\x90\x00", content_type="application/octet-stream")
        self.assertEqual(res.status_code, 400)
        self.assertIn("isn't allowed", str(res.data))
        self.assertEqual(self.add_file(name="page.html", data=b"<script>", content_type="text/html").status_code, 400)
        res = self.add_file(name="notes.pdf", data=b"<html>not a pdf</html>")
        self.assertEqual(res.status_code, 400)
        self.assertIn("don't match", str(res.data))
        self.assertEqual(self.add_file(name="empty.txt", data=b"", content_type="text/plain").status_code, 400)
        with override_settings(LESSON_RESOURCE_MAX_MB=1):
            self.assertEqual(self.add_file(data=PDF + b"0" * (1024 * 1024)).status_code, 400)
        self.assertEqual(self.add_file(name="worksheet.docx", data=DOCX).status_code, 201)
        self.assertEqual(self.add_file(name="notes.md", data=b"# Notes\n- x = 2", content_type="text/markdown").status_code, 201)

    def test_file_names_are_sanitised(self):
        res = self.add_file(name='../../etc/"evil"<name>.PDF')
        self.assertEqual(res.status_code, 201, res.data)
        self.assertEqual(res.data["file_name"], "evilname.pdf")

    def test_per_lesson_file_limit(self):
        with override_settings(LESSON_RESOURCES_PER_LESSON=2):
            self.assertEqual(self.add_file().status_code, 201)
            self.assertEqual(self.add_file().status_code, 201)
            self.assertEqual(self.add_file().status_code, 400)

    def test_owner_renames_and_deletes_and_the_stored_file_is_removed(self):
        rid = self.add_file().data["id"]
        resource = LessonResource.objects.get(pk=rid)
        storage, name = resource.file.storage, resource.file.name
        self.assertTrue(storage.exists(name))
        url = reverse("lesson-resource-detail", args=[rid])
        self.client.force_authenticate(self.other_tutor)
        self.assertEqual(self.client.patch(url, {"title": "Hacked"}).status_code, 403)
        self.client.force_authenticate(self.tutor)
        self.assertEqual(self.client.patch(url, {"title": "Slides (final)"}).data["title"], "Slides (final)")
        with self.captureOnCommitCallbacks(execute=True):
            self.assertEqual(self.client.delete(url).status_code, 204)
        self.assertFalse(storage.exists(name))

    def test_deleting_a_lesson_removes_its_files(self):
        self.add_file()
        resource = LessonResource.objects.get()
        storage, name = resource.file.storage, resource.file.name
        with self.captureOnCommitCallbacks(execute=True):
            self.lesson.delete()
        self.assertFalse(storage.exists(name))

    # --- listing ---------------------------------------------------------------------
    def test_lesson_and_course_show_the_file_list(self):
        self.add_file()
        self.client.force_authenticate(self.outsider)
        course = self.client.get(reverse("course-detail", args=[self.course.id])).data
        lesson = course["modules"][0]["lessons"][0]
        self.assertTrue(lesson["locked"])
        self.assertEqual(lesson["resources"][0]["file_name"], "Week 1 slides.pdf")  # visible like the outline...
        self.assertNotIn("file", lesson["resources"][0])
        res = self.client.get(reverse("lesson-resource-list"), {"lesson": self.lesson.id})
        self.assertEqual(len(res.data), 1)

    # --- downloading -----------------------------------------------------------------
    def download_link(self, user, rid=None):
        rid = rid or LessonResource.objects.order_by("id").first().id
        client = APIClient()
        client.force_authenticate(user)
        return client.post(reverse("lesson-resource-download", args=[rid]))

    def test_enrolled_student_downloads_the_file(self):
        self.add_file()
        res = self.download_link(self.student)
        self.assertEqual(res.status_code, 200, res.data)
        self.assertEqual(res.data["file_name"], "Week 1 slides.pdf")
        self.assertEqual(res.data["expires_in"], 300)
        file_res = APIClient().get(res.data["url"])  # a plain link: no JWT needed, the token is the credential
        self.assertEqual(file_res.status_code, 200)
        self.assertEqual(b"".join(file_res.streaming_content), PDF)
        self.assertIn('attachment; filename="Week 1 slides.pdf"', file_res["Content-Disposition"])
        self.assertEqual(file_res["Content-Type"], "application/pdf")
        self.assertEqual(file_res["X-Content-Type-Options"], "nosniff")
        self.assertEqual(LessonResource.objects.get().download_count, 1)

    def test_owner_and_admin_can_download_but_not_unenrolled_users(self):
        self.add_file()
        self.assertEqual(self.download_link(self.tutor).status_code, 200)
        self.assertEqual(self.download_link(self.admin).status_code, 200)
        res = self.download_link(self.outsider)
        self.assertEqual(res.status_code, 403)
        self.assertIn("Enroll", res.data["detail"])
        self.assertEqual(APIClient().post(reverse("lesson-resource-download", args=[LessonResource.objects.get().id])).status_code, 401)

    def test_download_links_expire_and_cannot_be_reused_for_other_files_or_after_unenrolling(self):
        self.add_file()
        self.add_file(name="second.pdf")
        first, second = LessonResource.objects.order_by("id")
        url = self.download_link(self.student).data["url"]
        self.assertEqual(APIClient().get(url).status_code, 200)
        # swap the file id in the link
        forged = url.replace(f"/lesson-resources/{first.id}/", f"/lesson-resources/{second.id}/")
        self.assertEqual(APIClient().get(forged).status_code, 403)
        # tampered or missing token
        self.assertEqual(APIClient().get(url[:-3] + "abc").status_code, 403)
        self.assertEqual(APIClient().get(reverse("lesson-resource-file", args=[first.id])).status_code, 403)
        # expired
        with patch("django.core.signing.time.time", return_value=time.time() + 301):
            self.assertEqual(APIClient().get(url).status_code, 403)
        # access is checked again when the file is fetched
        Enrollment.objects.filter(student=self.student).delete()
        self.assertEqual(APIClient().get(url).status_code, 404)

    def test_files_are_never_publicly_served(self):
        self.add_file()
        resource = LessonResource.objects.get()
        self.assertEqual(resource.file.url, "")
        self.assertIsInstance(resource.file.storage, PrivateFileSystemStorage)
        self.assertTrue(resource.file.path.startswith(self.private_dir))

    def test_students_cannot_see_files_of_draft_courses(self):
        self.add_file()
        self.course.status = "draft"
        self.course.save()
        self.assertEqual(self.download_link(self.student).status_code, 404)


class CloudinaryPrivateStorageTests(APITestCase):
    def test_uploads_privately_and_signs_expiring_download_links(self):
        import cloudinary
        cloudinary.config(cloud_name="demo", api_key="123", api_secret="secret")
        storage = CloudinaryPrivateStorage()
        with patch("cloudinary.uploader.upload") as up:
            name = storage.save("lesson_resources/7/Week 1.pdf", SimpleUploadedFile("Week 1.pdf", PDF))
        kwargs = up.call_args.kwargs
        self.assertEqual((kwargs["resource_type"], kwargs["type"]), ("raw", "private"))
        self.assertTrue(name.startswith("private:edumind/lesson_resources/7/week-1-") and name.endswith(".pdf"))
        self.assertEqual(storage.url(name), "")
        url = storage.signed_download_url(name, filename="Week 1.pdf", expires_in=300)
        self.assertTrue(url.startswith("https://api.cloudinary.com/v1_1/demo/raw/download?"))
        self.assertIn("type=private", url)
        self.assertIn("signature=", url)
        self.assertIn("expires_at=", url)
        with patch("cloudinary.uploader.destroy") as destroy:
            storage.delete(name)
        destroy.assert_called_once_with(name.removeprefix("private:"), resource_type="raw", type="private", invalidate=True)
