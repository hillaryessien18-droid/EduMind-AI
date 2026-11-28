import { render, screen } from "@testing-library/react";
import { MemoryRouter } from "react-router-dom";
import { vi } from "vitest";
import { api } from "../../lib/api";
import type { PublicCatalog } from "../../lib/types";
import CatalogTeaser from "./CatalogTeaser";

const catalog: PublicCatalog = {
  total_courses: 8,
  total_categories: 3,
  results: [{
    id: 1, title: "Introduction to UI/UX Design",
    category: { id: 1, name: "Design", slug: "design", color: "orange" },
    instructor: { id: 2, display_name: "Tony Stark" }, thumbnail: null, level: "beginner",
    price: "50.00", original_price: "100.00", discount_percent: 50, class_hours: 24, duration_weeks: 6, lesson_count: 6, student_count: 3,
  }],
};

const renderTeaser = () => render(<MemoryRouter><CatalogTeaser /></MemoryRouter>);

describe("CatalogTeaser", () => {
  afterEach(() => vi.restoreAllMocks());

  it("previews published courses and sends visitors to sign up", async () => {
    vi.spyOn(api, "get").mockResolvedValue({ data: catalog });
    renderTeaser();
    expect(await screen.findByText("Introduction to UI/UX Design")).toBeInTheDocument();
    expect(screen.getByText("8 courses across 3 categories")).toBeInTheDocument();
    expect(screen.getByText("24 hrs of live classes")).toBeInTheDocument();
    expect(screen.getByText("6 weeks (~1.5 months)")).toBeInTheDocument();
    expect(screen.getByRole("link", { name: /Introduction to UI\/UX Design/ })).toHaveAttribute("href", "/register");
    expect(screen.getByRole("link", { name: "Sign up to see all 8" })).toHaveAttribute("href", "/register");
  });

  it("renders nothing when the catalog can't be loaded", async () => {
    const get = vi.spyOn(api, "get").mockRejectedValue(new Error("offline"));
    const { container } = renderTeaser();
    await vi.waitFor(() => expect(get).toHaveBeenCalled());
    expect(container).toBeEmptyDOMElement();
  });
});
