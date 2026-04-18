/** @type {import('tailwindcss').Config} */
export default {
  content: ["./index.html", "./src/**/*.{js,jsx}"],
  theme: {
    extend: {
      colors: {
        ink: "#16323C",
        sand: "#F7F1E8",
        brand: "#0E7C7B",
        accent: "#F3B562"
      }
    }
  },
  plugins: []
};
