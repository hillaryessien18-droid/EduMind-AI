import { render, screen } from "@testing-library/react";
import TutorCard from "./TutorCard";

describe("TutorCard", () => {
  it("shows the tutor's profile and teaching record", () => {
    render(<TutorCard tutor={{ id: 1, display_name: "Grace Mensah", expertise: "Agile & Scrum", bio: "Agile coach.", course_count: 2, student_count: 41 }} />);
    expect(screen.getByText("Grace Mensah")).toBeInTheDocument();
    expect(screen.getByText("Agile & Scrum")).toBeInTheDocument();
    expect(screen.getByText("Agile coach.")).toBeInTheDocument();
    expect(screen.getByText(/students taught so far/)).toHaveTextContent("41 students taught so far");
    expect(screen.getByText(/published/)).toHaveTextContent("2 published courses");
  });
});
