/** @type {import('tailwindcss').Config} */
export default {
  content: ["./index.html", "./src/**/*.{ts,tsx}"],
  theme: {
    extend: {
      colors: {
        brand: {
          50: "#eef6ff",
          100: "#d9ecff",
          500: "#3872f2",
          600: "#2a5cd6",
          700: "#1f47ab",
        },
        risk: {
          low: "#2f9e44",
          medium: "#f08c00",
          high: "#e8590c",
          critical: "#c92a2a",
        },
      },
    },
  },
  plugins: [],
};
