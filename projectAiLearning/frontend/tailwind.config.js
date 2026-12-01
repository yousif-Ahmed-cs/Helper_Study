export default {
  content: ["./index.html", "./src/**/*.{js,jsx}"],
  theme: {
    extend: {
      colors: {
        ink: "#1E1259",     // sidebar + text
        brand: "#7B5CFA",   // buttons, charts
        lav: "#EEEBFF",     // cards
        hl: "#FFD84D",      // active nav / highlights
        mint: "#2BB594",
        coral: "#E5604D",
        sky: "#5B7CFA",
      },
      fontFamily: { sans: ["Poppins", "sans-serif"], display: ["Poppins", "sans-serif"] },
    },
  },
  plugins: [],
};
