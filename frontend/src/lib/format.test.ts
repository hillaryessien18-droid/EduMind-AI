import { formatDuration, formatPrice, initials, formatBytes } from "./format";

describe("format helpers", () => {
  it("formats file sizes", () => {
    expect(formatBytes(1)).toBe("1 byte");
    expect(formatBytes(830)).toBe("830 bytes");
    expect(formatBytes(20_480)).toBe("20 KB");
    expect(formatBytes(2_516_582)).toBe("2.4 MB");
  });

  it("formats prices", () => {
    expect(formatPrice("50.00")).toBe("₦50");
    expect(formatPrice("19.99")).toBe("₦19.99");
    expect(formatPrice("0")).toBe("Free");
  });
  it("formats course duration in weeks and months", () => {
    expect(formatDuration(1)).toBe("1 week");
    expect(formatDuration(6)).toBe("6 weeks (~1.5 months)");
    expect(formatDuration(8)).toBe("8 weeks (~2 months)");
    expect(formatDuration(13)).toBe("13 weeks (~3 months)");
  });
  it("builds initials", () => {
    expect(initials("Ubong Essien Eyo")).toBe("UE");
  });
});
