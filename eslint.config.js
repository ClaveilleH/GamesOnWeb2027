import js from "@eslint/js";
import globals from "globals";

export default [
  // .claude/skills/dream-loop/ est une compétence tierce copiée telle quelle (docs/maping/METHODE.md).
  { ignores: ["dist/", "playwright-report/", "test-results/", ".claude/skills/dream-loop/"] },
  js.configs.recommended,
  {
    languageOptions: {
      ecmaVersion: "latest",
      sourceType: "module",
      globals: globals.browser,
    },
  },
  {
    // Les tests et la configuration tournent sous Node ; les rappels de page.evaluate, dans la page.
    files: ["tests/**/*.js", "*.config.js"],
    languageOptions: { globals: { ...globals.node, ...globals.browser } },
  },
];
