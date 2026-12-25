"""Stop reading an upload as soon as it passes the lesson-file limit.

Placed first in request.upload_handlers, so the bytes past the limit are never written
to memory or a temporary file; the view then answers 413.
"""
from django.core.files.uploadhandler import FileUploadHandler, StopUpload


class LessonFileSizeLimitHandler(FileUploadHandler):
    def __init__(self, request=None, *, limit: int):
        super().__init__(request)
        self.limit = limit
        self.received = 0
        self.exceeded = False

    def receive_data_chunk(self, raw_data, start):
        self.received += len(raw_data)
        if self.received > self.limit:
            self.exceeded = True
            # connection_reset: don't read (and discard) the rest of the body either.
            raise StopUpload(connection_reset=True)
        return raw_data  # pass the chunk on to the normal memory/temp-file handlers

    def file_complete(self, file_size):
        return None  # the next handler builds the UploadedFile
