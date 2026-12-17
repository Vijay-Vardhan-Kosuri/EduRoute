import { render, screen } from "@testing-library/react";
import { describe, expect, it } from "vitest";
import { StatusBadge, StatCard } from "../components/ui";

describe("EduRoute UI components", () => {
  it("renders StatusBadge with readable label", () => {
    render(<StatusBadge status="in_progress" />);
    expect(screen.getByText("in progress")).toBeInTheDocument();
  });

  it("renders StatCard metric and hint", () => {
    render(
      <StatCard label="Active Routes" value={12} hint="All operational" />,
    );
    expect(screen.getByText("Active Routes")).toBeInTheDocument();
    expect(screen.getByText("12")).toBeInTheDocument();
    expect(screen.getByText("All operational")).toBeInTheDocument();
  });
});
