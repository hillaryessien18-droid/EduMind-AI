import { fireEvent, render, screen } from "@testing-library/react";
import type { Lesson } from "../../lib/types";
import LessonVideos from "./LessonVideos";

const lesson = {
  id: 1, module: 1, title: "Lists and loops", content: "", video_url: "", video_id: "aaaaaaaaaaa",
  more_videos: [
    { id: "bbbbbbbbbbb", title: "Loops in 10 minutes", channel: "Code School" },
    { id: "ccccccccccc", title: "List practice", channel: "" },
  ],
  estimated_minutes: 10, order: 1, completed: false, locked: false, resources: [],
} satisfies Lesson;

const playerSrc = () => screen.getByTitle(/^Video:/).getAttribute("src");

describe("LessonVideos", () => {
  it("plays the main video first and switches to a picked one", () => {
    render(<LessonVideos lesson={lesson} />);
    expect(playerSrc()).toContain("/embed/aaaaaaaaaaa?");
    expect(screen.getByText("Videos for this session (3)")).toBeInTheDocument();

    fireEvent.click(screen.getByRole("button", { name: /Loops in 10 minutes/ }));
    expect(playerSrc()).toContain("/embed/bbbbbbbbbbb?");
    expect(screen.getByRole("button", { name: /Loops in 10 minutes/ })).toHaveAttribute("aria-pressed", "true");
  });

  it("shows nothing without any video, and no list for a single one", () => {
    const { container, rerender } = render(<LessonVideos lesson={{ ...lesson, video_id: null, more_videos: [] }} />);
    expect(container).toBeEmptyDOMElement();
    rerender(<LessonVideos key="one" lesson={{ ...lesson, more_videos: [] }} />);
    expect(playerSrc()).toContain("/embed/aaaaaaaaaaa?");
    expect(screen.queryByText(/Videos for this session/)).toBeNull();
  });
});
