// script.js: builds one card per entry in PORTFOLIO (defined in portfolio-data.js).
// Card order: image, title, week, audience label, summary, tools, two links.
// Text goes in with textContent, so card content is never read as HTML.

(function () {
  "use strict";

  var grid = document.getElementById("card-grid");
  if (!grid) { return; }

  if (typeof PORTFOLIO === "undefined" || !Array.isArray(PORTFOLIO)) {
    var msg = document.createElement("p");
    msg.textContent = "Portfolio items could not be loaded. Check that portfolio-data.js is in the same folder as index.html.";
    grid.appendChild(msg);
    return;
  }

  // A link is usable if it is a non-empty string and not a [PAT: ...] placeholder.
  function isUsable(value) {
    return typeof value === "string" && value.trim() !== "" && value.trim().charAt(0) !== "[";
  }

  function el(tag, className, text) {
    var node = document.createElement(tag);
    if (className) { node.className = className; }
    if (text !== undefined && text !== null) { node.textContent = text; }
    return node;
  }

  function linkItem(href, label, cardTitle) {
    var li = el("li");
    if (isUsable(href)) {
      var a = el("a", null, label);
      a.href = href;
      a.setAttribute("aria-label", label + ": " + cardTitle);
      if (/\.pdf($|#)/i.test(href) || /^https?:/i.test(href)) {
        a.target = "_blank";
        a.rel = "noopener";
      }
      li.appendChild(a);
    } else {
      li.appendChild(el("span", "link-pending", label + " (coming soon)"));
    }
    return li;
  }

  function buildCard(item) {
    var card = el("article", "card");
    if (item.id) { card.id = item.id; }

    // Image on top. If there is no image, or the file fails to load, the card just starts with the title.
    if (isUsable(item.image)) {
      var figure = el("figure", "card-image");
      var img = el("img");
      img.src = "images/" + item.image;
      img.alt = item.imageAlt || "";
      img.loading = "lazy";
      img.width = 1200;
      img.height = 750;
      img.addEventListener("error", function () {
        if (figure.parentNode) { figure.parentNode.removeChild(figure); }
      });
      figure.appendChild(img);
      card.appendChild(figure);
    }

    var body = el("div", "card-body");
    body.appendChild(el("h3", "card-title", item.title));

    var meta = el("p", "card-meta");
    meta.appendChild(el("span", "card-week", "Week " + item.week));
    var isTechnical = item.audience === "Technical";
    meta.appendChild(el("span", "label " + (isTechnical ? "label-technical" : "label-non-technical"), item.audience));
    body.appendChild(meta);

    body.appendChild(el("p", "card-summary", item.summary));

    if (item.tools) {
      var tools = el("p", "card-tools");
      tools.appendChild(el("strong", null, "Tools: "));
      tools.appendChild(document.createTextNode(item.tools));
      body.appendChild(tools);
    }

    var links = el("ul", "card-links");
    links.appendChild(linkItem(item.link, "View artifact", item.title));
    links.appendChild(linkItem(item.howMadeLink, "How this was made", item.title));
    body.appendChild(links);

    card.appendChild(body);
    return card;
  }

  PORTFOLIO.forEach(function (item) {
    grid.appendChild(buildCard(item));
  });
})();
