import { act, render, screen } from "@testing-library/react";
import { MemoryRouter, Route, Routes, useNavigate } from "react-router-dom";
import { afterEach, describe, expect, it, vi } from "vitest";
import { api } from "../lib/api";
import type { Course } from "../lib/types";
import CourseDetail from "./CourseDetail";

vi.mock("../context/AuthContext", () => ({ useAuth: () => ({ user: null }) }));

const course = (id: number, title: string): Course => ({
  id, title, slug: `c${id}`, description: "", category: null,
  instructor: { id: 9, display_name: "Ada", expertise: "", bio: "", course_count: 1, student_count: 0 } as Course["instructor"],
  thumbnail: null, level: "beginner", status: "published", price: "0", original_price: null, discount_percent: 0,
  class_hours: null, duration_weeks: null, lesson_count: 0, student_count: 0, is_enrolled: false, created_at: "", modules: [],
});

let goTo: (path: string) => void = () => {};
function Nav() { goTo = useNavigate(); return null; }

describe("CourseDetail", () => {
  afterEach(() => vi.restoreAllMocks());

  it("never lets a slower response for the previous course replace the current one", async () => {
    const pending: Record<string, (value: { data: Course }) => void> = {};
    vi.spyOn(api, "get").mockImplementation((url: string) => {
      if (url.startsWith("/quizzes/")) return Promise.resolve({ data: { results: [] } });
      return new Promise((resolve) => { pending[url] = resolve as (v: { data: Course }) => void; });
    });
    render(
      <MemoryRouter initialEntries={["/courses/1"]}>
        <Nav />
        <Routes><Route path="/courses/:id" element={<CourseDetail />} /></Routes>
      </MemoryRouter>,
    );
    act(() => goTo("/courses/2"));
    await act(async () => { pending["/courses/2/"]({ data: course(2, "Course Two") }); });
    expect(await screen.findByText("Course Two")).toBeInTheDocument();
    await act(async () => { pending["/courses/1/"]({ data: course(1, "Course One") }); }); // arrives late
    expect(screen.getByText("Course Two")).toBeInTheDocument();
    expect(screen.queryByText("Course One")).toBeNull();
  });
});
