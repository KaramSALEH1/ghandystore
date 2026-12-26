/** @type {import('tailwindcss').Config} */
module.exports = {
  content: [
    "./base/templates/**/*.html",
    "./item/templates/**/*.html",
    "./templates/**/*.html",
    "./{base,item}/**/*.py",
    // Classes toggled from JS (e.g. header-solid) must be scanned too, or they are purged.
    "./static/ghandy/*.js",
  ],
  theme: {
    extend: {
      colors: {
        // Olive — from the "thank you" card background (#5E5E4B)
        primary: {
          50: "#f6f6f1",
          100: "#ebebe2",
          200: "#d6d6c6",
          300: "#b9b9a2",
          400: "#96967c",
          500: "#78785f",
          600: "#5e5e4b",
          700: "#4c4c3d",
          800: "#3d3d32",
          900: "#2f2f27",
        },
        // Sand/beige — from the "thank you" card lettering (#EBD6C3)
        secondary: {
          50: "#fcf8f4",
          100: "#f7efe6",
          200: "#ebd6c3",
          300: "#e0c3a8",
          400: "#d2aa87",
          500: "#c2906a",
          600: "#a87554",
          700: "#8a5e45",
          800: "#6f4c39",
          900: "#5a3f31",
        },
        success: {
          50: "#eefbf3",
          500: "#22a06b",
          700: "#156f4a",
        },
        warning: {
          50: "#fffaeb",
          500: "#d78f00",
          700: "#9b5f00",
        },
        danger: {
          50: "#fff1f1",
          500: "#dc4c64",
          700: "#a73549",
        },
        neutral: {
          50: "#f8f8f7",
          100: "#f1f1ef",
          200: "#e4e3de",
          300: "#d2d0c8",
          400: "#a5a197",
          500: "#7b766a",
          600: "#5f5a4f",
          700: "#464237",
          800: "#343027",
          900: "#26231d",
        },
      },
      fontFamily: {
        heading: ["El Messiri", "ui-sans-serif", "system-ui", "Segoe UI", "Arial", "sans-serif"],
        body: ["El Messiri", "ui-sans-serif", "system-ui", "Segoe UI", "Arial", "sans-serif"],
      },
      spacing: {
        18: "4.5rem",
      },
      borderRadius: {
        xl2: "1.25rem",
      },
      boxShadow: {
        soft: "0 10px 30px rgba(38,35,29,0.08)",
      },
      typography: {
        DEFAULT: {
          css: {
            color: "#464237",
          },
        },
      },
    },
  },
  plugins: [],
};
