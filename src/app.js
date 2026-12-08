(function () {
  "use strict";

  var root = document.documentElement;
  var body = document.body;
  var mqDesktop = window.matchMedia("(min-width: 1025px)");
  var sidebar = document.getElementById("sidebar");
  var overlay = document.getElementById("overlay");
  var menuBtn = document.getElementById("menuBtn");
  var sidebarClose = document.getElementById("sidebarClose");
  var themeBtn = document.getElementById("themeToggle");
  var toc = document.getElementById("toc");
  var tocSearch = document.getElementById("tocSearch");
  var searchClear = document.getElementById("searchClear");
  var searchCount = document.getElementById("searchCount");
  var collapseAll = document.getElementById("collapseAll");
  var progressBar = document.getElementById("progressBar");
  var crumbUnit = document.getElementById("crumbUnit");
  var crumbLecture = document.getElementById("crumbLecture");
  var railChapters = document.getElementById("railChapters");
  var railSections = document.getElementById("railSections");
  var railTabs = Array.prototype.slice.call(document.querySelectorAll(".rail-tab"));
  var jumpFab = document.getElementById("jumpFab");
  var jumpDialog = document.getElementById("jumpDialog");
  var jumpBody = document.getElementById("jumpBody");
  var galleryDialog = document.getElementById("galleryDialog");
  var galleryTitle = document.getElementById("galleryTitle");
  var gallerySub = document.getElementById("gallerySub");
  var galleryImage = document.getElementById("galleryImage");
  var galleryCaption = document.getElementById("galleryCaption");
  var galleryThumbs = document.getElementById("galleryThumbs");
  var galleryPrev = document.getElementById("galleryPrev");
  var galleryNext = document.getElementById("galleryNext");

  var THEME_KEY = "es1022y-theme";
  var NAV_KEY = "es1022y-nav";

  /* --------------------------------------------------------------- theme */
  function setTheme(theme, persist) {
    root.dataset.theme = theme;
    if (persist) {
      try { localStorage.setItem(THEME_KEY, theme); } catch (e) {}
    }
    if (themeBtn) {
      var isDark = theme === "dark";
      themeBtn.setAttribute("aria-pressed", String(isDark));
      themeBtn.setAttribute("aria-label", isDark ? "切换到日间模式" : "切换到夜间模式");
      themeBtn.setAttribute("title", isDark ? "日间模式" : "夜间模式");
      var label = themeBtn.querySelector(".label");
      if (label) label.textContent = isDark ? "日间" : "夜间";
    }
    var meta = document.querySelector('meta[name="theme-color"]');
    if (meta) meta.setAttribute("content", theme === "dark" ? "#0b1017" : "#f4f0e7");
  }
  if (themeBtn) {
    themeBtn.addEventListener("click", function () {
      setTheme(root.dataset.theme === "dark" ? "light" : "dark", true);
    });
  }
  setTheme(root.dataset.theme === "dark" ? "dark" : "light", false);

  /* ------------------------------------------------------------- sidebar */
  function isMobileNav() { return !mqDesktop.matches; }

  function setNav(open) {
    if (isMobileNav()) {
      body.classList.toggle("nav-open", open);
      if (menuBtn) menuBtn.setAttribute("aria-expanded", String(open));
      if (open && sidebarClose) sidebarClose.focus({ preventScroll: true });
    } else {
      root.classList.toggle("nav-collapsed", !open);
      if (menuBtn) menuBtn.setAttribute("aria-expanded", String(open));
      try { localStorage.setItem(NAV_KEY, open ? "open" : "closed"); } catch (e) {}
    }
  }

  try {
    if (mqDesktop.matches && localStorage.getItem(NAV_KEY) === "closed") {
      root.classList.add("nav-collapsed");
    }
  } catch (e) {}

  if (menuBtn) {
    menuBtn.addEventListener("click", function () {
      if (isMobileNav()) setNav(!body.classList.contains("nav-open"));
      else setNav(root.classList.contains("nav-collapsed"));
    });
  }
  if (sidebarClose) sidebarClose.addEventListener("click", function () { setNav(false); });
  if (overlay) overlay.addEventListener("click", function () { setNav(false); });

  document.addEventListener("keydown", function (e) {
    if (e.key === "Escape" && body.classList.contains("nav-open")) setNav(false);
    var tag = (e.target && e.target.tagName || "").toLowerCase();
    var typing = tag === "input" || tag === "textarea" || tag === "select" || (e.target && e.target.isContentEditable);
    if (e.key === "/" && !typing && !e.metaKey && !e.ctrlKey && !e.altKey) {
      e.preventDefault();
      if (isMobileNav()) setNav(true);
      if (tocSearch) { tocSearch.focus(); tocSearch.select(); }
    }
  });

  if (mqDesktop.addEventListener) {
    mqDesktop.addEventListener("change", function () {
      body.classList.remove("nav-open");
      if (menuBtn) menuBtn.setAttribute("aria-expanded", String(!root.classList.contains("nav-collapsed")));
    });
  }

  /* --------------------------------------------------------- TOC groups */
  var unitGroups = Array.prototype.slice.call(document.querySelectorAll(".nav-unit"));

  unitGroups.forEach(function (group) {
    var toggle = group.querySelector(".unit-toggle");
    if (!toggle) return;
    toggle.addEventListener("click", function () {
      var open = group.classList.toggle("open");
      toggle.setAttribute("aria-expanded", String(open));
      updateCollapseAllLabel();
    });
  });

  function anyGroupOpen() { return unitGroups.some(function (g) { return g.classList.contains("open"); }); }

  function updateCollapseAllLabel() {
    if (!collapseAll) return;
    collapseAll.textContent = anyGroupOpen() ? "全部收起" : "全部展开";
  }

  if (collapseAll) {
    collapseAll.addEventListener("click", function () {
      var open = !anyGroupOpen();
      unitGroups.forEach(function (g) {
        g.classList.toggle("open", open);
        var t = g.querySelector(".unit-toggle");
        if (t) t.setAttribute("aria-expanded", String(open));
      });
      updateCollapseAllLabel();
    });
  }

  /* --------------------------------------------------------------- search */
  var savedOpenState = null;

  function restoreOpenState() {
    if (!savedOpenState) return;
    unitGroups.forEach(function (g, i) {
      g.classList.toggle("open", !!savedOpenState[i]);
      var t = g.querySelector(".unit-toggle");
      if (t) t.setAttribute("aria-expanded", String(!!savedOpenState[i]));
    });
    savedOpenState = null;
    updateCollapseAllLabel();
  }

  function clearSearch() {
    if (!tocSearch) return;
    tocSearch.value = "";
    if (searchClear) searchClear.classList.remove("show");
    unitGroups.forEach(function (g) {
      g.classList.remove("hidden", "search-hidden");
      Array.prototype.forEach.call(g.querySelectorAll(".nav-lecture"), function (a) {
        a.classList.remove("hidden");
      });
    });
    var empty = document.getElementById("searchEmpty");
    if (empty) empty.classList.remove("show");
    if (searchCount) searchCount.textContent = "20 LECTURES";
    restoreOpenState();
    tocSearch.focus();
  }

  if (tocSearch) {
    tocSearch.addEventListener("input", function () {
      var q = tocSearch.value.trim().toLowerCase();
      if (searchClear) searchClear.classList.toggle("show", !!q);
      if (!q) {
        var empty0 = document.getElementById("searchEmpty");
        if (empty0) empty0.classList.remove("show");
        unitGroups.forEach(function (g) {
          g.classList.remove("hidden");
          Array.prototype.forEach.call(g.querySelectorAll(".nav-lecture"), function (a) { a.classList.remove("hidden"); });
        });
        if (searchCount) searchCount.textContent = "20 LECTURES";
        restoreOpenState();
        return;
      }

      if (!savedOpenState) {
        savedOpenState = unitGroups.map(function (g) { return g.classList.contains("open"); });
      }

      var terms = q.split(/\s+/).filter(Boolean);
      var matches = 0;

      unitGroups.forEach(function (group) {
        var visible = 0;
        Array.prototype.forEach.call(group.querySelectorAll(".nav-lecture"), function (a) {
          var hay = (a.getAttribute("data-search") || a.textContent || "").toLowerCase();
          var hit = terms.every(function (t) { return hay.indexOf(t) !== -1; });
          a.classList.toggle("hidden", !hit);
          if (hit) visible += 1;
        });
        group.classList.toggle("hidden", visible === 0);
        if (visible > 0) {
          group.classList.add("open");
          var toggle = group.querySelector(".unit-toggle");
          if (toggle) toggle.setAttribute("aria-expanded", "true");
        }
        matches += visible;
      });

      if (searchCount) searchCount.textContent = matches + (matches === 1 ? " LECTURE" : " LECTURES");
      var empty = document.getElementById("searchEmpty");
      if (empty) empty.classList.toggle("show", matches === 0);
      updateCollapseAllLabel();
    });

    tocSearch.addEventListener("keydown", function (e) {
      if (e.key === "Escape") { e.preventDefault(); clearSearch(); }
    });
  }
  if (searchClear) searchClear.addEventListener("click", clearSearch);

  // A plain #top anchor would be offset by html { scroll-padding-top };
  // make “回到顶部” mean the actual top of the document.
  document.addEventListener("click", function (e) {
    var link = e.target.closest('a[href="#top"]');
    if (!link) return;
    e.preventDefault();
    window.scrollTo(0, 0);
  });

  /* --------------------------------------------------------------- toast? */
  // Clicking a TOC link on mobile should close the drawer before scrolling.
  if (toc) {
    toc.addEventListener("click", function (e) {
      var a = e.target.closest("a[href^='#']");
      if (a && isMobileNav()) setNav(false);
    });
  }

  /* ------------------------------------------------------------- scrollspy */
  var articles = Array.prototype.slice.call(document.querySelectorAll("article.lecture[id]"));
  var navLinks = Array.prototype.slice.call(document.querySelectorAll(".nav-lecture"));
  var railLinks = Array.prototype.slice.call(document.querySelectorAll(".rail-link"));
  var navById = {};
  navLinks.forEach(function (a) { navById[a.getAttribute("href").slice(1)] = a; });
  var railById = {};
  railLinks.forEach(function (a) { railById[a.getAttribute("href").slice(1)] = a; });

  // Full-text search: article data-search contains the complete lecture text,
  // while the sidebar link starts with a compact metadata string. Merge them so
  // typing a concept (e.g. "spring") still surfaces the right lecture.
  articles.forEach(function (article) {
    var link = navById[article.id];
    if (!link) return;
    var extra = article.getAttribute("data-search") || "";
    var base = link.getAttribute("data-search") || "";
    link.setAttribute("data-search", (base + " " + extra).toLowerCase());
  });
  var activeLectureId = "";
  var activeSectionId = "";
  var formulaHub = document.getElementById("formulas");
  var ticking = false;
  var sectionSignature = "";

  function setActiveLink(link, active) {
    if (!link) return;
    link.classList.toggle("active", active);
    if (active) link.setAttribute("aria-current", "true");
    else link.removeAttribute("aria-current");
  }

  function buildSectionRail(article) {
    if (!railSections) return;
    var headings = Array.prototype.slice.call(article.querySelectorAll("h4[id]"));
    var signature = article.id + ":" + headings.map(function (h) { return h.id; }).join("|");
    if (signature === sectionSignature) {
      updateSectionLinks();
      return;
    }
    sectionSignature = signature;
    railSections.innerHTML = "";
    if (!headings.length) {
      var p = document.createElement("p");
      p.className = "rail-empty";
      p.textContent = "本讲没有小节，直接按顺序阅读。";
      railSections.appendChild(p);
      return;
    }
    var label = document.createElement("div");
    label.className = "rail-unit-label";
    label.textContent = "L" + article.getAttribute("data-num") + " · 本讲小节";
    railSections.appendChild(label);
    headings.forEach(function (h, i) {
      var a = document.createElement("a");
      a.href = "#" + h.id;
      a.className = "rail-sec-link";
      a.setAttribute("data-section", h.id);
      a.textContent = h.getAttribute("data-toc") || h.textContent.replace(/\s+/g, " ").trim();
      if (i === 0) a.classList.add("active");
      railSections.appendChild(a);
    });
    updateSectionLinks();
  }

  function updateSectionLinks() {
    if (!railSections) return;
    var links = Array.prototype.slice.call(railSections.querySelectorAll(".rail-sec-link"));
    links.forEach(function (a) {
      var id = a.getAttribute("data-section");
      var active = id === activeSectionId;
      a.classList.toggle("active", active);
      if (active) a.setAttribute("aria-current", "true");
      else a.removeAttribute("aria-current");
    });
  }

  function updateScrollState() {
    ticking = false;
    var y = window.scrollY || window.pageYOffset || 0;
    var vh = window.innerHeight || root.clientHeight;
    var docH = Math.max(body.scrollHeight, root.scrollHeight);
    var maxScroll = Math.max(1, docH - vh);
    if (progressBar) progressBar.style.width = Math.min(100, Math.max(0, (y / maxScroll) * 100)).toFixed(2) + "%";

    if (!articles.length) return;
    var threshold = 104;
    var onFormulas = formulaHub && formulaHub.getBoundingClientRect().top <= threshold;
    if (onFormulas) {
      if (activeLectureId !== "__formulas") {
        activeLectureId = "__formulas";
        activeSectionId = "";
        navLinks.forEach(function (a) { setActiveLink(a, false); });
        railLinks.forEach(function (a) { setActiveLink(a, false); });
        if (crumbUnit) crumbUnit.textContent = "Review";
        if (crumbLecture) crumbLecture.textContent = "公式速查";
        if (railSections) {
          railSections.innerHTML = '<p class="rail-empty">公式速查是本页最后的汇总区，<br>不隶属于某一讲。</p>';
        }
        sectionSignature = "";
      }
      return;
    }
    if (activeLectureId === "__formulas") activeLectureId = "";

    var currentArticle = articles[0];
    for (var i = 0; i < articles.length; i++) {
      if (articles[i].getBoundingClientRect().top <= threshold) currentArticle = articles[i];
      else break;
    }
    if (y + vh >= docH - 4) currentArticle = articles[articles.length - 1];

    var currentSection = null;
    var headings = Array.prototype.slice.call(currentArticle.querySelectorAll("h4[id]"));
    for (var j = 0; j < headings.length; j++) {
      if (headings[j].getBoundingClientRect().top <= threshold + 12) currentSection = headings[j];
      else break;
    }

    var newLectureId = currentArticle.id;
    var newSectionId = currentSection ? currentSection.id : "";
    var lectureChanged = newLectureId !== activeLectureId;
    activeLectureId = newLectureId;
    activeSectionId = newSectionId;

    if (lectureChanged) {
      navLinks.forEach(function (a) { setActiveLink(a, a.getAttribute("href") === "#" + activeLectureId); });
      railLinks.forEach(function (a) { setActiveLink(a, a.getAttribute("href") === "#" + activeLectureId); });
      var activeRail = railById[activeLectureId];
      if (activeRail) {
        var panel = railChapters;
        if (panel) {
          var r = activeRail.getBoundingClientRect();
          var p = panel.getBoundingClientRect();
          if (r.top < p.top + 8 || r.bottom > p.bottom - 8) {
            panel.scrollTop += r.top - p.top - p.height / 2;
          }
        }
      }
      buildSectionRail(currentArticle);
      updateCrumb(currentArticle);
    } else {
      updateSectionLinks();
    }

    if (currentSection) {
      var secLink = railSections ? railSections.querySelector('[data-section="' + currentSection.id + '"]') : null;
      if (secLink && !secLink.classList.contains("active")) {
        Array.prototype.forEach.call(railSections.querySelectorAll(".rail-sec-link.active"), function (a) {
          a.classList.remove("active");
        });
        secLink.classList.add("active");
      }
    }
  }

  function updateCrumb(article) {
    var unit = article.closest(".unit");
    if (crumbLecture) {
      var t = article.getAttribute("data-short") || article.getAttribute("data-title") || "";
      crumbLecture.textContent = "L" + article.getAttribute("data-num") + " · " + t;
    }
    if (crumbUnit && unit) {
      crumbUnit.textContent = "Unit " + unit.getAttribute("data-num");
    }
    var activeNav = navById[article.id];
    if (activeNav && toc) {
      var r = activeNav.getBoundingClientRect();
      var p = toc.getBoundingClientRect();
      if (r.top < p.top + 18 || r.bottom > p.bottom - 18) {
        toc.scrollTop += r.top - p.top - toc.clientHeight / 2 + r.height / 2;
      }
    }
  }

  function onScroll() {
    if (!ticking) {
      ticking = true;
      window.requestAnimationFrame(updateScrollState);
    }
  }
  window.addEventListener("scroll", onScroll, { passive: true });
  window.addEventListener("resize", onScroll);
  updateScrollState();

  /* ----------------------------------------------------------- rail tabs */
  function switchRailTab(name) {
    railTabs.forEach(function (b) {
      var active = b.getAttribute("data-tab") === name;
      b.classList.toggle("active", active);
      b.setAttribute("aria-selected", String(active));
    });
    if (railChapters) railChapters.hidden = name !== "chapters";
    if (railSections) railSections.hidden = name !== "sections";
    if (name === "sections") {
      var art = document.getElementById(activeLectureId);
      if (art) buildSectionRail(art);
      else if (railSections && !railSections.innerHTML.trim()) {
        railSections.innerHTML = '<p class="rail-empty">公式速查没有小节链接。</p>';
      }
    }
  }
  railTabs.forEach(function (b) {
    b.addEventListener("click", function () { switchRailTab(b.getAttribute("data-tab")); });
  });
  switchRailTab("chapters");

  /* --------------------------------------------------------- jump dialog */
  function buildJumpBody() {
    if (!jumpBody) return;
    jumpBody.innerHTML = "";
    if (railChapters) {
      var chapterClone = railChapters.cloneNode(true);
      chapterClone.removeAttribute("id");
      chapterClone.hidden = false;
      var heading = document.createElement("div");
      heading.className = "jump-section-title";
      heading.textContent = "全部讲次";
      jumpBody.appendChild(heading);
      jumpBody.appendChild(chapterClone);
    }
    var art = document.getElementById(activeLectureId);
    if (art) {
      var headings = Array.prototype.slice.call(art.querySelectorAll("h4[id]"));
      if (headings.length) {
        var t = document.createElement("div");
        t.className = "jump-section-title";
        t.textContent = "本讲小节";
        jumpBody.appendChild(t);
        headings.forEach(function (h) {
          var a = document.createElement("a");
          a.className = "rail-sec-link";
          a.href = "#" + h.id;
          a.textContent = h.getAttribute("data-toc") || h.textContent.replace(/\s+/g, " ").trim();
          a.style.marginLeft = "7px";
          a.style.borderLeft = "1px solid var(--line)";
          jumpBody.appendChild(a);
        });
      }
    }
  }

  if (jumpFab && jumpDialog) {
    jumpFab.addEventListener("click", function () {
      buildJumpBody();
      if (typeof jumpDialog.showModal === "function") jumpDialog.showModal();
      else jumpDialog.setAttribute("open", "");
    });
    jumpDialog.addEventListener("click", function (e) {
      if (e.target.closest("a[href^='#']")) jumpDialog.close();
      if (e.target === jumpDialog) jumpDialog.close();
    });
  }

  /* ------------------------------------------------------------- gallery */
  var galleryItems = [];
  var galleryIndex = 0;

  function pad(n) { return String(n).padStart(2, "0"); }

  function renderGallery(index) {
    if (!galleryItems.length) return;
    galleryIndex = (index + galleryItems.length) % galleryItems.length;
    var item = galleryItems[galleryIndex];
    galleryImage.src = item.src;
    galleryImage.alt = item.alt;
    galleryCaption.textContent = item.alt;
    Array.prototype.forEach.call(galleryThumbs.querySelectorAll(".gallery-thumb"), function (b, i) {
      b.classList.toggle("active", i === galleryIndex);
    });
    var active = galleryThumbs.querySelectorAll(".gallery-thumb")[galleryIndex];
    if (active) active.scrollIntoView({ block: "nearest", inline: "nearest" });
  }

  function openGallery(btn) {
    if (!galleryDialog) return;
    var lecture = btn.getAttribute("data-lecture");
    var count = parseInt(btn.getAttribute("data-count") || "0", 10);
    var title = btn.getAttribute("data-title") || "原始课件";
    var num = btn.getAttribute("data-num") || "";
    if (!count) return;

    galleryTitle.textContent = "L" + num + " · " + title;
    gallerySub.textContent = "共 " + count + " 张 · 原始讲义裁切 · 点击缩略图切换，← → 翻页";
    galleryThumbs.innerHTML = "";
    galleryItems = [];

    for (var i = 1; i <= count; i++) {
      var src = "assets/slides/" + lecture + "-" + pad(i) + ".webp";
      var alt = "L" + num + " · Slide " + pad(i) + " / " + pad(count);
      galleryItems.push({ src: src, alt: alt });
      var b = document.createElement("button");
      b.type = "button";
      b.className = "gallery-thumb";
      b.setAttribute("aria-label", "查看 " + alt);
      var img = document.createElement("img");
      img.src = src;
      img.alt = "";
      img.loading = "lazy";
      img.decoding = "async";
      b.appendChild(img);
      (function (idx) {
        b.addEventListener("click", function () { renderGallery(idx); });
      })(i - 1);
      galleryThumbs.appendChild(b);
    }

    renderGallery(0);
    if (typeof galleryDialog.showModal === "function") galleryDialog.showModal();
    else galleryDialog.setAttribute("open", "");
  }

  Array.prototype.forEach.call(document.querySelectorAll(".slides-btn"), function (btn) {
    btn.addEventListener("click", function () { openGallery(btn); });
  });

  if (galleryDialog) {
    var galleryClose = galleryDialog.querySelector(".dialog-close");
    if (galleryClose) galleryClose.addEventListener("click", function () { galleryDialog.close(); });
    galleryDialog.addEventListener("click", function (e) {
      if (e.target === galleryDialog) galleryDialog.close();
    });
    if (galleryPrev) galleryPrev.addEventListener("click", function () { renderGallery(galleryIndex - 1); });
    if (galleryNext) galleryNext.addEventListener("click", function () { renderGallery(galleryIndex + 1); });
    document.addEventListener("keydown", function (e) {
      if (!galleryDialog.open) return;
      if (e.key === "ArrowLeft") { e.preventDefault(); renderGallery(galleryIndex - 1); }
      if (e.key === "ArrowRight") { e.preventDefault(); renderGallery(galleryIndex + 1); }
    });
  }

  /* ----------------------------------------------------- jump dialog links */
  if (jumpDialog) {
    jumpDialog.addEventListener("keydown", function (e) {
      if (e.key === "Escape") jumpDialog.close();
    });
  }

  /* ----------------------------------------------------------- theme sync */
  if (window.matchMedia) {
    var darkQuery = window.matchMedia("(prefers-color-scheme: dark)");
    if (darkQuery.addEventListener) {
      darkQuery.addEventListener("change", function (e) {
        try {
          if (!localStorage.getItem(THEME_KEY)) setTheme(e.matches ? "dark" : "light", false);
        } catch (err) {}
      });
    }
  }

  // Keep year current in footer, if present.
  var yearEl = document.getElementById("year");
  if (yearEl) yearEl.textContent = String(new Date().getFullYear());

  // Avoid the browser restoring an old scroll position mid-layout.
  if ("scrollRestoration" in history) history.scrollRestoration = "manual";
})();
