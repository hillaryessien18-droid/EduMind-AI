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

  it("ignores a late quiz list for the previous course", async () => {
    const quizzes: Record<string, (v: unknown) => void> = {};
    vi.spyOn(api, "get").mockImplementation((url: string, config?: { params?: unknown }) => {
      const params = (config?.params ?? {}) as { course?: string };
      if (url.startsWith("/quizzes/")) return new Promise((resolve) => { quizzes[String(params.course)] = resolve; });
      const id = Number(url.split("/")[2]);
      return Promise.resolve({ data: course(id, `Course ${id}`) });
    });
    render(
      <MemoryRouter initialEntries={["/courses/1"]}>
        <Nav />
        <Routes><Route path="/courses/:id" element={<CourseDetail />} /></Routes>
      </MemoryRouter>,
    );
    await screen.findByText("Course 1");
    act(() => goTo("/courses/2"));
    await screen.findByText("Course 2");
    const quiz = (title: string) => ({ data: { results: [{ id: 1, title, kind: "quiz", locked: false, question_count: 3 }] } });
    await act(async () => { quizzes["2"](quiz("Quiz for course 2")); });
    await act(async () => { quizzes["1"](quiz("Quiz for course 1")); }); // late answer for the old course
    expect(screen.getByText("Quiz for course 2")).toBeInTheDocument();
    expect(screen.queryByText("Quiz for course 1")).toBeNull();
  });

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
