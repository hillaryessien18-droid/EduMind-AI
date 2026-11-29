/** @type {import('tailwindcss').Config} */
export default {
  content: ["./index.html", "./src/**/*.{ts,tsx}"],
  darkMode: "class",
  theme: {
    extend: {
      fontFamily: {
        sans: ["Inter", "ui-sans-serif", "system-ui", "sans-serif"],
      },
      colors: {
        // Neutral charcoal for dark mode (the "navy" name is kept so existing classes still apply).
        navy: { 900: "#1C1D1F", 800: "#25272B", 700: "#2F3237" },
        brand: {
          50: "#EEF0FF", 100: "#E0E4FF", 200: "#C7CDFE", 300: "#A5ACFC",
          400: "#8187F8", 500: "#6366F1", 600: "#4F46E5", 700: "#4338CA",
        },
        accent: { 500: "#8B5CF6", 600: "#7C3AED" },
        // Neutral light grey page background behind white surfaces; purple is kept for accents only.
        canvas: "#F7F9FA",
      },
      boxShadow: {
        card: "0 1px 2px rgba(16, 24, 40, 0.04), 0 1px 3px rgba(16, 24, 40, 0.06)",
        shell: "0 2px 4px rgba(0, 0, 0, 0.04), 0 8px 24px -8px rgba(0, 0, 0, 0.08)",
      },
    },
  },
  plugins: [],
};
