import { fireEvent, render, screen } from "@testing-library/react";
import PasswordInput from "./PasswordInput";

const field = () => screen.getByLabelText("Password") as HTMLInputElement;
const renderField = (reveal = false) =>
  render(<label>Password<PasswordInput reveal={reveal} defaultValue="s3cret-pass" /></label>);

describe("PasswordInput", () => {
  it("hides the password until the toggle is pressed", () => {
    renderField();
    expect(field().type).toBe("password");
    fireEvent.click(screen.getByRole("button", { name: "Show password" }));
    expect(field().type).toBe("text");
    fireEvent.click(screen.getByRole("button", { name: "Hide password" }));
    expect(field().type).toBe("password");
  });

  it("reveals the password when asked to, e.g. after a failed sign-in", () => {
    const { rerender } = renderField();
    rerender(<label>Password<PasswordInput reveal defaultValue="s3cret-pass" /></label>);
    expect(field().type).toBe("text");
  });
});
