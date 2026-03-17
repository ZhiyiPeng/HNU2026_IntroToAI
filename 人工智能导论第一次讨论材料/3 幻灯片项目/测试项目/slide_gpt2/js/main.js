class SlideController {
  constructor() {
    this.totalSlides = 16;
    this.currentSlide = 1;
    this.isAnimating = false;

    this.slideNames = [
      "",
      "01-cover",
      "02-agenda",
      "03-preface-love-mindset",
      "04-love-stages",
      "05-swot",
      "06-self-upgrade",
      "07-find-circles",
      "08-first-interaction",
      "09-flirting-boundaries",
      "10-define-relationship",
      "11-nvc-communication",
      "12-boundaries-venn",
      "13-five-love-languages",
      "14-crisis-checklist",
      "15-breakup-growth",
      "16-closing",
    ];

    this.init();
  }

  init() {
    this.bindKeyboard();
    this.bindNavigation();
    this.bindTouch();
    this.updateIndicator();
  }

  bindKeyboard() {
    document.addEventListener("keydown", (e) => {
      const activeTag = document.activeElement?.tagName?.toLowerCase();
      if (activeTag === "input" || activeTag === "textarea" || e.isComposing) return;

      switch (e.key) {
        case "ArrowRight":
        case "ArrowDown":
        case " ":
        case "PageDown":
          e.preventDefault();
          this.nextSlide();
          break;
        case "ArrowLeft":
        case "ArrowUp":
        case "PageUp":
          e.preventDefault();
          this.prevSlide();
          break;
        case "Home":
          e.preventDefault();
          this.goToSlide(1);
          break;
        case "End":
          e.preventDefault();
          this.goToSlide(this.totalSlides);
          break;
        case "f":
        case "F":
          e.preventDefault();
          this.toggleFullscreen();
          break;
      }
    });
  }

  bindNavigation() {
    document.getElementById("prevBtn")?.addEventListener("click", () => this.prevSlide());
    document.getElementById("nextBtn")?.addEventListener("click", () => this.nextSlide());
    document
      .getElementById("fullscreenBtn")
      ?.addEventListener("click", () => this.toggleFullscreen());
  }

  bindTouch() {
    let touchStartX = 0;
    let touchStartY = 0;

    document.addEventListener(
      "touchstart",
      (e) => {
        if (!e.touches?.length) return;
        touchStartX = e.touches[0].clientX;
        touchStartY = e.touches[0].clientY;
      },
      { passive: true }
    );

    document.addEventListener(
      "touchend",
      (e) => {
        if (!e.changedTouches?.length) return;
        const endX = e.changedTouches[0].clientX;
        const endY = e.changedTouches[0].clientY;

        const diffX = touchStartX - endX;
        const diffY = touchStartY - endY;

        if (Math.abs(diffX) < 50) return;
        if (Math.abs(diffX) < Math.abs(diffY)) return;

        diffX > 0 ? this.nextSlide() : this.prevSlide();
      },
      { passive: true }
    );
  }

  nextSlide() {
    if (this.isAnimating) return;
    if (this.currentSlide >= this.totalSlides) return;
    this.goToSlide(this.currentSlide + 1);
  }

  prevSlide() {
    if (this.isAnimating) return;
    if (this.currentSlide <= 1) return;
    this.goToSlide(this.currentSlide - 1);
  }

  goToSlide(num) {
    if (this.isAnimating) return;
    if (num < 1 || num > this.totalSlides || num === this.currentSlide) return;

    const iframe = document.getElementById("slideFrame");
    if (!iframe) return;

    const name = this.slideNames[num];
    if (!name) return;

    this.isAnimating = true;
    iframe.style.opacity = "0";

    window.setTimeout(() => {
      iframe.src = `slides/${name}.html`;
      this.currentSlide = num;
      this.updateIndicator();

      window.setTimeout(() => {
        iframe.style.opacity = "1";
        this.isAnimating = false;
      }, 120);
    }, 200);
  }

  updateIndicator() {
    const indicator = document.getElementById("pageIndicator");
    if (indicator) indicator.textContent = `${this.currentSlide} / ${this.totalSlides}`;

    const prevBtn = document.getElementById("prevBtn");
    const nextBtn = document.getElementById("nextBtn");

    if (prevBtn) prevBtn.style.opacity = this.currentSlide === 1 ? "0.35" : "1";
    if (nextBtn) nextBtn.style.opacity = this.currentSlide === this.totalSlides ? "0.35" : "1";
  }

  toggleFullscreen() {
    if (!document.fullscreenElement) {
      document.documentElement.requestFullscreen?.();
    } else {
      document.exitFullscreen?.();
    }
  }
}

document.addEventListener("DOMContentLoaded", () => {
  window.slideController = new SlideController();
});
