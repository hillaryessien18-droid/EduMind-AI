import { render, screen } from "@testing-library/react";
import { MemoryRouter, Route, Routes } from "react-router-dom";
import { vi } from "vitest";
import { api } from "../lib/api";
import type { Certificate } from "../lib/types";
import CertificatePage from "./Certificate";

vi.mock("../context/AuthContext", () => ({ useAuth: () => ({ user: null }) }));

const cert: Certificate = {
  code: "EDM-1A2B3C4D", course: 1, student_name: "Demo Student", course_title: "Introduction to UI/UX Design",
  instructor_name: "Tony Stark", class_hours: 24, duration_weeks: 6, issued_at: "2026-11-20T10:00:00Z",
};

describe("Certificate page", () => {
  afterEach(() => vi.restoreAllMocks());

  it("shows who completed which course, with the tutor and certificate ID", async () => {
    const get = vi.spyOn(api, "get").mockResolvedValue({ data: cert });
    render(
      <MemoryRouter initialEntries={["/certificates/EDM-1A2B3C4D"]}>
        <Routes><Route path="/certificates/:code" element={<CertificatePage />} /></Routes>
      </MemoryRouter>,
    );
    expect(await screen.findByText("Demo Student")).toBeInTheDocument();
    expect(get).toHaveBeenCalledWith("/certificates/EDM-1A2B3C4D/");
    expect(screen.getByText("Introduction to UI/UX Design")).toBeInTheDocument();
    expect(screen.getByText("Tony Stark")).toBeInTheDocument();
    expect(screen.getByText("24 hours of live online classes · 6 weeks (~1.5 months)")).toBeInTheDocument();
    expect(screen.getByText(/Certificate ID EDM-1A2B3C4D/)).toBeInTheDocument();
  });
});
