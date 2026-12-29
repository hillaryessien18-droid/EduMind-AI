import { render, screen } from "@testing-library/react";
import { MemoryRouter } from "react-router-dom";
import CourseProgress from "./CourseProgress";

const base = {
  lessons_done: 9, lessons_total: 9, quizzes_passed: 1, quizzes_total: 3,
  tests_passed: 0, tests_total: 1, pass_percent: 60, complete: false,
};

describe("CourseProgress", () => {
  it("points to the final test once the lessons are done", () => {
    render(<MemoryRouter><CourseProgress progress={base} /></MemoryRouter>);
    expect(screen.getByText("Next: pass with 60% or more")).toBeInTheDocument();
    expect(screen.getByRole("progressbar", { name: "Lessons: 9 of 9" })).toHaveAttribute("aria-valuenow", "9");
    expect(screen.getByText("90% of the way to your certificate")).toBeInTheDocument();
    expect(screen.queryByText("View your certificate")).toBeNull();
  });

  it("links the certificate when the course is complete", () => {
    render(<MemoryRouter><CourseProgress progress={{ ...base, tests_passed: 1, complete: true }} certificate="EDM-1A2B3C4D" /></MemoryRouter>);
    expect(screen.getByText("Course complete")).toBeInTheDocument();
    expect(screen.getByRole("link", { name: "View your certificate" })).toHaveAttribute("href", "/certificates/EDM-1A2B3C4D");
  });
});
