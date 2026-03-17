class SlideController {
  constructor() {
    this.slideNames = [
      '',
      '01-cover',
      '02-team',
      '03-toc',
      '04-section-problem',
      '05-problem',
      '06-problem-summary',
      '07-section-astar',
      '08-astar-intro',
      '09-code',
      '10-visualization',
      '11-section-proof',
      '12-concepts',
      '13-proof-visual',
      '14-proof-summary',
      '15-section-ga',
      '16-ga-intro',
      '17-ga-mindmap',
      '18-compare',
      '19-section-appendix',
      '20-appendix',
      '21-thanks'
    ];
    this.totalSlides = this.slideNames.length - 1;
    this.currentSlide = 1;
    this.isTransitioning = false;
    this.init();
  }

  init() {
    this.frame = document.getElementById('slideFrame');
    this.pageIndicator = document.getElementById('pageIndicator');
    this.prevBtn = document.getElementById('prevBtn');
    this.nextBtn = document.getElementById('nextBtn');
    this.fullscreenBtn = document.getElementById('fullscreenBtn');

    this.bindKeyboard();
    this.bindNavigation();
    this.bindTouch();
    this.updateSlide();
  }

  bindKeyboard() {
    document.addEventListener('keydown', (e) => {
      switch(e.key) {
        case 'ArrowRight':
        case ' ':
        case 'PageDown':
          e.preventDefault();
          this.nextSlide();
          break;
        case 'ArrowLeft':
        case 'PageUp':
          e.preventDefault();
          this.prevSlide();
          break;
        case 'Home':
          e.preventDefault();
          this.goToSlide(1);
          break;
        case 'End':
          e.preventDefault();
          this.goToSlide(this.totalSlides);
          break;
        case 'f':
        case 'F':
          e.preventDefault();
          this.toggleFullscreen();
          break;
        case 'Escape':
          if (document.fullscreenElement) {
            document.exitFullscreen();
          }
          break;
      }
    });
  }

  bindNavigation() {
    if (this.prevBtn) {
      this.prevBtn.addEventListener('click', () => this.prevSlide());
    }
    if (this.nextBtn) {
      this.nextBtn.addEventListener('click', () => this.nextSlide());
    }
    if (this.fullscreenBtn) {
      this.fullscreenBtn.addEventListener('click', () => this.toggleFullscreen());
    }
  }

  bindTouch() {
    let touchStartX = 0;
    let touchEndX = 0;
    const minSwipeDistance = 50;

    document.addEventListener('touchstart', (e) => {
      touchStartX = e.changedTouches[0].screenX;
    }, { passive: true });

    document.addEventListener('touchend', (e) => {
      touchEndX = e.changedTouches[0].screenX;
      const distance = touchStartX - touchEndX;

      if (Math.abs(distance) > minSwipeDistance) {
        if (distance > 0) {
          this.nextSlide();
        } else {
          this.prevSlide();
        }
      }
    }, { passive: true });
  }

  goToSlide(num) {
    if (this.isTransitioning) return;
    if (num < 1 || num > this.totalSlides) return;
    if (num === this.currentSlide) return;

    this.isTransitioning = true;
    this.currentSlide = num;
    this.updateSlide();

    setTimeout(() => {
      this.isTransitioning = false;
    }, 400);
  }

  nextSlide() {
    if (this.currentSlide < this.totalSlides) {
      this.goToSlide(this.currentSlide + 1);
    }
  }

  prevSlide() {
    if (this.currentSlide > 1) {
      this.goToSlide(this.currentSlide - 1);
    }
  }

  updateSlide() {
    const slideName = this.slideNames[this.currentSlide];
    if (this.frame && slideName) {
      this.frame.src = `slides/${slideName}.html`;
    }
    if (this.pageIndicator) {
      this.pageIndicator.textContent = `${this.currentSlide} / ${this.totalSlides}`;
    }
    this.updateNavButtons();
  }

  updateNavButtons() {
    if (this.prevBtn) {
      this.prevBtn.disabled = this.currentSlide <= 1;
      this.prevBtn.style.opacity = this.currentSlide <= 1 ? '0.3' : '1';
    }
    if (this.nextBtn) {
      this.nextBtn.disabled = this.currentSlide >= this.totalSlides;
      this.nextBtn.style.opacity = this.currentSlide >= this.totalSlides ? '0.3' : '1';
    }
  }

  toggleFullscreen() {
    if (!document.fullscreenElement) {
      document.documentElement.requestFullscreen().catch(err => {
        console.log('Fullscreen error:', err);
      });
    } else {
      document.exitFullscreen();
    }
  }
}

document.addEventListener('DOMContentLoaded', () => {
  window.slideController = new SlideController();
});
