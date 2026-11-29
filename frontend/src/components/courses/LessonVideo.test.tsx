import { render, screen } from "@testing-library/react";
import { describe, expect, it } from "vitest";
import LessonVideo from "./LessonVideo";

describe("LessonVideo", () => {
  it("plays the video on the page and sends a referrer YouTube accepts", () => {
    render(<LessonVideo videoId="kPPFNrlN3zo" title="The CIA triad" />);
    const frame = screen.getByTitle("Video: The CIA triad");
    expect(frame.getAttribute("src")).toMatch(/^https:\/\/www\.youtube\.com\/embed\/kPPFNrlN3zo\?/);
    expect(frame.getAttribute("src")).toContain("playsinline=1");
    expect(frame).toHaveAttribute("referrerpolicy", "strict-origin-when-cross-origin");
    expect(frame).toHaveAttribute("allowfullscreen");
    expect(screen.queryByRole("link")).toBeNull();
  });
});
