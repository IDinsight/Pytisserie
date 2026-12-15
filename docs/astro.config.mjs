import { defineConfig } from "astro/config";
import starlight from "./versioning.mjs";

export default defineConfig({
  site: "https://idinsight.github.io",
  base: "/Pytisserie",
  integrations: [
    starlight({
      title: "pytisserie",
      description:
        "A data set management layer. At an early stage: the pytisserie command only reports its version.",
      favicon: "/favicon.svg",
      social: [
        {
          icon: "github",
          label: "GitHub repository",
          href: "https://github.com/IDinsight/Pytisserie",
        },
      ],
      // Inter is served from the site itself, so pages load no outside fonts.
      customCss: ["@fontsource-variable/inter", "./src/styles/custom.css"],
      components: {
        PageTitle: "./src/components/PageTitle.astro",
        Sidebar: "./src/components/Sidebar.astro",
        SiteTitle: "./src/components/SiteTitle.astro",
      },
      sidebar: [
        {
          label: "Overview",
          slug: "index",
        },
        {
          label: "Contributing",
          items: [
            "contributing/development",
            "contributing/docs-site",
            "contributing/releases",
          ],
        },
      ],
    }),
  ],
});
