import { fireEvent, render, screen } from "@testing-library/react";
import { describe, expect, it, vi } from "vitest";
import LandingPage from "@/app/page";

vi.mock("next/navigation", () => ({
  useRouter: () => ({ push: vi.fn() }),
}));

describe("LandingPage", () => {
  it("renders editorial headline and switches preview tabs accessibly", () => {
    render(<LandingPage />);

    expect(
      screen.getByRole("heading", { level: 1 })
    ).toHaveTextContent(/An honest/i);

    const filesTab = screen.getByRole("tab", { name: "01 My Files" });
    const insightsTab = screen.getByRole("tab", { name: "02 Insights" });
    const planTab = screen.getByRole("tab", { name: "03 Plan & Story" });

    expect(insightsTab).toHaveAttribute("aria-selected", "true");
    fireEvent.click(filesTab);
    expect(filesTab).toHaveAttribute("aria-selected", "true");
    expect(screen.getByText(/4 FILES ADDED · 142 ENTRIES/i)).toBeInTheDocument();

    fireEvent.click(planTab);
    expect(planTab).toHaveAttribute("aria-selected", "true");
    expect(screen.getByText(/0 LEAKS FOUND/i)).toBeInTheDocument();
  });
});
