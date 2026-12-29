import { fireEvent, render, screen, waitFor } from "@testing-library/react";
import { beforeEach, describe, expect, it, vi } from "vitest";
import type { Lesson } from "../../lib/types";
import LessonResources from "./LessonResources";

const post = vi.fn();
const del = vi.fn();
vi.mock("../../lib/api", () => ({
  api: { post: (...a: unknown[]) => post(...a), delete: (...a: unknown[]) => del(...a) },
  errorMessage: (_e: unknown, fallback = "Failed") => fallback,
}));

const lesson = (over: Partial<Lesson> = {}): Lesson => ({
  id: 7, module: 1, title: "Linear equations", content: "", video_url: "", video_id: "abcdefghijk", more_videos: [],
  estimated_minutes: 20, order: 0, completed: false, locked: false,
  resources: [
    { id: 11, title: "Week 1 slides", file_name: "week1.pdf", file_size: 2_516_582, extension: "pdf", order: 0 },
    { id: 12, title: "Practice sheet", file_name: "sheet.xlsx", file_size: 20_480, extension: "xlsx", order: 1 },
  ],
  ...over,
});

describe("LessonResources", () => {
  beforeEach(() => { post.mockReset(); del.mockReset(); });

  it("lists the session's files and downloads through a short-lived link", async () => {
    post.mockResolvedValue({ data: { url: "https://files.example/signed?token=abc", file_name: "week1.pdf" } });
    const clicked: HTMLAnchorElement[] = [];
    const click = vi.spyOn(HTMLAnchorElement.prototype, "click").mockImplementation(function (this: HTMLAnchorElement) { clicked.push(this); });
    render(<LessonResources lesson={lesson()} canManage={false} onChanged={vi.fn()} onMessage={vi.fn()} />);
    expect(screen.getByText("Session files")).toBeInTheDocument();
    expect(screen.getByText("PDF · 2.4 MB · week1.pdf")).toBeInTheDocument();
    expect(screen.getByText("XLSX · 20 KB · sheet.xlsx")).toBeInTheDocument();
    expect(screen.queryByLabelText(/Remove/)).toBeNull();
    expect(screen.queryByText("Add file")).toBeNull();
    fireEvent.click(screen.getByRole("button", { name: "Download Week 1 slides" }));
    await waitFor(() => expect(click).toHaveBeenCalled());
    expect(post).toHaveBeenCalledWith("/lesson-resources/11/download/");
    // The browser is sent to exactly the short-lived link the API returned, with the original file name.
    expect(clicked[0].href).toBe("https://files.example/signed?token=abc");
    expect(clicked[0].getAttribute("download")).toBe("week1.pdf");
    expect(document.body.contains(clicked[0])).toBe(false);
    click.mockRestore();
  });

  it("shows files as locked until the student enrolls", () => {
    render(<LessonResources lesson={lesson({ locked: true })} canManage={false} onChanged={vi.fn()} onMessage={vi.fn()} />);
    expect(screen.getByText("Enroll in the course to download these files.")).toBeInTheDocument();
    expect(screen.queryByRole("button", { name: /Download/ })).toBeNull();
    expect(screen.getAllByLabelText("Locked: enroll to download")).toHaveLength(2);
  });

  it("renders nothing for students when a lesson has no files", () => {
    const { container } = render(<LessonResources lesson={lesson({ resources: [] })} canManage={false} onChanged={vi.fn()} onMessage={vi.fn()} />);
    expect(container).toBeEmptyDOMElement();
  });

  it("reuses the same upload key when an upload is retried", async () => {
    post.mockRejectedValueOnce(new Error("timeout")).mockRejectedValueOnce(new Error("timeout")).mockResolvedValue({ data: {} });
    const onMessage = vi.fn();
    render(<LessonResources lesson={lesson({ resources: [] })} canManage onChanged={vi.fn()} onMessage={onMessage} />);
    fireEvent.change(screen.getByLabelText("File"), { target: { files: [new File(["%PDF"], "a.pdf")] } });
    const form = screen.getByRole("button", { name: "Add file" }).closest("form")!;
    fireEvent.submit(form);
    await waitFor(() => expect(onMessage).toHaveBeenCalledWith(expect.any(String), true));
    fireEvent.submit(form);
    await waitFor(() => expect(onMessage).toHaveBeenCalledTimes(2));
    expect(post).toHaveBeenCalledTimes(2);
    const keys = post.mock.calls.map((c) => (c[2] as { headers: Record<string, string> }).headers["Idempotency-Key"]);
    expect(keys[0]).toBe(keys[1]);
    // editing the title before retrying makes it a different upload, with a new key
    fireEvent.change(screen.getByLabelText("Title (optional)"), { target: { value: "Renamed" } });
    fireEvent.submit(form);
    await waitFor(() => expect(post).toHaveBeenCalledTimes(3));
    const retitledKey = (post.mock.calls[2][2] as { headers: Record<string, string> }).headers["Idempotency-Key"];
    expect(retitledKey).not.toBe(keys[0]);
    // choosing another file starts a new upload with a new key
    fireEvent.change(screen.getByLabelText("File"), { target: { files: [new File(["%PDF"], "b.pdf")] } });
    fireEvent.submit(form);
    await waitFor(() => expect(post).toHaveBeenCalledTimes(4));
    expect((post.mock.calls[3][2] as { headers: Record<string, string> }).headers["Idempotency-Key"]).not.toBe(retitledKey);
  });

  it("lets the course author upload and remove files", async () => {
    post.mockResolvedValue({ data: {} });
    del.mockResolvedValue({});
    vi.spyOn(window, "confirm").mockReturnValue(true);
    const onChanged = vi.fn();
    const onMessage = vi.fn();
    render(<LessonResources lesson={lesson({ resources: [] })} canManage onChanged={onChanged} onMessage={onMessage} />);
    expect(screen.getByText(/No files yet/)).toBeInTheDocument();
    const file = new File(["%PDF-1.7"], "notes.pdf", { type: "application/pdf" });
    fireEvent.change(screen.getByLabelText("File"), { target: { files: [file] } });
    fireEvent.change(screen.getByLabelText("Title (optional)"), { target: { value: "Lecture notes" } });
    // jsdom's constraint validation can't see files set programmatically, so submit the form directly.
    fireEvent.submit(screen.getByRole("button", { name: "Add file" }).closest("form")!);
    await waitFor(() => expect(onChanged).toHaveBeenCalled());
    const [url, body, config] = post.mock.calls[0] as [string, FormData, { headers: Record<string, string> }];
    expect(url).toBe("/lesson-resources/");
    expect(config.headers["Idempotency-Key"]).toMatch(/^[0-9a-f-]{36}$/);
    expect(body.get("lesson")).toBe("7");
    expect((body.get("file") as File).name).toBe("notes.pdf");
    expect(body.get("title")).toBe("Lecture notes");

    render(<LessonResources lesson={lesson()} canManage onChanged={onChanged} onMessage={onMessage} />);
    fireEvent.click(screen.getByRole("button", { name: "Remove Week 1 slides" }));
    await waitFor(() => expect(del).toHaveBeenCalledWith("/lesson-resources/11/"));
  });
});
