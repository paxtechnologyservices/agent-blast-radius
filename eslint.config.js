export default [
  {
    files: ["site/static/js/**/*.js"],
    languageOptions: {
      ecmaVersion: 2022,
      sourceType: "script",
      globals: {
        window: "readonly",
        document: "readonly",
        navigator: "readonly",
        location: "readonly",
        requestAnimationFrame: "readonly",
        cancelAnimationFrame: "readonly",
        IntersectionObserver: "readonly",
        matchMedia: "readonly",
        setTimeout: "readonly",
        clearTimeout: "readonly",
        URL: "readonly",
        CSS: "readonly",
      },
    },
    rules: {
      "no-unused-vars": ["error", { "args": "none" }],
      "no-undef": "error",
      "eqeqeq": "error",
      "no-var": "error",
    },
  },
];
