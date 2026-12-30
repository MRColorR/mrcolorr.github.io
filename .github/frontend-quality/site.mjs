export const site = {
  baseURL: "http://127.0.0.1:4177",
  serverCommand: `"${process.env.PORTFOLIO_PYTHON || "python3"}" -m http.server 4177 --bind 127.0.0.1 --directory ../../dist`,
  locales: { en: "/", it: "/it/", es: "/es/", "pt-BR": "/pt-br/", fr: "/fr/", de: "/de/", "zh-Hans": "/zh-hans/" },
  widths: [320, 375, 768, 1024, 1440],
  themes: ["light", "dark"],
};
