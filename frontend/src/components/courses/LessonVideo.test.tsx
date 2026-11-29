import { render, screen } from "@testing-library/react";
import { describe, expect, it } from "vitest";
import LessonVideo from "./LessonVideo";

describe("LessonVideo", () => {
  it("embeds only the video id and sends a referrer YouTube accepts", () => {
    render(<LessonVideo videoId="kPPFNrlN3zo" title="The CIA triad" />);
    const frame = screen.getByTitle("Video: The CIA triad");
    expect(frame.getAttribute("src")).toMatch(/^https:\/\/www\.youtube-nocookie\.com\/embed\/kPPFNrlN3zo\?/);
    expect(frame).toHaveAttribute("referrerpolicy", "strict-origin-when-cross-origin");
    expect(frame).toHaveAttribute("allowfullscreen");
    expect(screen.getByRole("link", { name: /watch on youtube/i })).toHaveAttribute("href", "https://www.youtube.com/watch?v=kPPFNrlN3zo");
  });
});
