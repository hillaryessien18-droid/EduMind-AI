import { render, screen } from "@testing-library/react";
import { MemoryRouter } from "react-router-dom";
import { vi } from "vitest";
import { api } from "../lib/api";
import Landing from "./Landing";

vi.mock("../context/AuthContext", () => ({ useAuth: () => ({ user: null }) }));

describe("Landing", () => {
  afterEach(() => vi.restoreAllMocks());

  it("shows the app tour video, a playable sample lesson and screenshots of each feature", async () => {
    vi.spyOn(api, "get").mockResolvedValue({ data: { total_courses: 0, total_categories: 0, results: [] } });
    const { container } = render(<MemoryRouter><Landing /></MemoryRouter>);

    const video = container.querySelector("video")!;
    expect(video.getAttribute("src")).toMatch(/^\/home\/tour\.webm/);
    expect(video).toHaveAttribute("controls");
    expect(screen.getByTitle("Video: Setting up Python and your first program").getAttribute("src"))
      .toMatch(/^https:\/\/www\.youtube\.com\/embed\/Sg4GMVMdOPo\?/);

    for (const name of ["Your learning at a glance", "Courses with video lessons", "An AI tutor that explains", "Quizzes and a gradebook"]) {
      expect(screen.getByAltText(`EduMind screen: ${name}`)).toBeInTheDocument();
    }
    expect(await screen.findByText("See EduMind in action")).toBeInTheDocument();
  });
});
