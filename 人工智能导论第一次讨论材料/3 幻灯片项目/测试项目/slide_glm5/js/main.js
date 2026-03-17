const slideNames = [
  '',
  '01-cover',
  '02-toc',
  '03-chapter1-1',
  '04-chapter1-2',
  '05-chapter2-1',
  '06-chapter2-2',
  '07-chapter3-1',
  '08-chapter3-2',
  '09-chapter4-1',
  '10-chapter4-2',
  '11-chapter5-1',
  '12-chapter5-2',
  '13-chapter6-1',
  '14-chapter6-2',
  '15-ending'
];

class SlideController {
  constructor() {
    this.totalSlides = slideNames.length - 1;
    this.currentSlide = 1;
    this.isTransitioning = false;
    this.touchStartX = 0;
    this.touchEndX = 0;
    this.init();
  }

  init() {
    this.bindKeyboard();
    this.bindNavigation();
    this.bindTouch();
    this.updatePageIndicator();
    this.preloadSlides();
  }

  preloadSlides() {
    for (let i = 1; i <= this.totalSlides; i++) {
      const link = document.createElement('link');
      link.rel = 'prefetch';
      link.href = `slides/${slideNames[i]}.html`;
      document.head.appendChild(link);
    }
  }

  bindKeyboard() {
    document.addEventListener('keydown', (e) => {
      if (this.isTransitioning) return;

      switch (e.key) {
        case 'ArrowRight':
        case 'ArrowDown':
        case ' ':
        case 'PageDown':
          e.preventDefault();
          this.nextSlide();
          break;
        case 'ArrowLeft':
        case 'ArrowUp':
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
    const prevBtn = document.getElementById('prevBtn');
    const nextBtn = document.getElementById('nextBtn');
    const fullscreenBtn = document.getElementById('fullscreenBtn');

    if (prevBtn) {
      prevBtn.addEventListener('click', () => this.prevSlide());
    }

    if (nextBtn) {
      nextBtn.addEventListener('click', () => this.nextSlide());
    }

    if (fullscreenBtn) {
      fullscreenBtn.addEventListener('click', () => this.toggleFullscreen());
    }
  }

  bindTouch() {
    const container = document.querySelector('.presentation-container');
    if (!container) return;

    container.addEventListener('touchstart', (e) => {
      this.touchStartX = e.changedTouches[0].screenX;
    }, { passive: true });

    container.addEventListener('touchend', (e) => {
      this.touchEndX = e.changedTouches[0].screenX;
      this.handleSwipe();
    }, { passive: true });
  }

  handleSwipe() {
    const swipeThreshold = 50;
    const diff = this.touchStartX - this.touchEndX;

    if (Math.abs(diff) < swipeThreshold) return;

    if (diff > 0) {
      this.nextSlide();
    } else {
      this.prevSlide();
    }
  }

  goToSlide(num) {
    if (this.isTransitioning) return;
    if (num < 1 || num > this.totalSlides) return;
    if (num === this.currentSlide) return;

    this.isTransitioning = true;
    this.currentSlide = num;

    const frame = document.getElementById('slideFrame');
    if (frame) {
      frame.style.opacity = '0';
      frame.style.transform = 'scale(0.98)';
      
      setTimeout(() => {
        frame.src = `slides/${slideNames[num]}.html`;
        frame.onload = () => {
          frame.style.opacity = '1';
          frame.style.transform = 'scale(1)';
          this.isTransitioning = false;
        };
      }, 200);
    }

    this.updatePageIndicator();
    this.updateNavigationButtons();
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

  updatePageIndicator() {
    const indicator = document.getElementById('pageIndicator');
    if (indicator) {
      indicator.textContent = `${this.currentSlide} / ${this.totalSlides}`;
    }
  }

  updateNavigationButtons() {
    const prevBtn = document.getElementById('prevBtn');
    const nextBtn = document.getElementById('nextBtn');

    if (prevBtn) {
      prevBtn.style.opacity = this.currentSlide === 1 ? '0.3' : '1';
      prevBtn.style.pointerEvents = this.currentSlide === 1 ? 'none' : 'auto';
    }

    if (nextBtn) {
      nextBtn.style.opacity = this.currentSlide === this.totalSlides ? '0.3' : '1';
      nextBtn.style.pointerEvents = this.currentSlide === this.totalSlides ? 'none' : 'auto';
    }
  }

  toggleFullscreen() {
    const container = document.querySelector('.presentation-container') || document.documentElement;
    
    if (!document.fullscreenElement) {
      if (container.requestFullscreen) {
        container.requestFullscreen();
      } else if (container.webkitRequestFullscreen) {
        container.webkitRequestFullscreen();
      } else if (container.msRequestFullscreen) {
        container.msRequestFullscreen();
      }
    } else {
      if (document.exitFullscreen) {
        document.exitFullscreen();
      } else if (document.webkitExitFullscreen) {
        document.webkitExitFullscreen();
      } else if (document.msExitFullscreen) {
        document.msExitFullscreen();
      }
    }
  }
}

document.addEventListener('DOMContentLoaded', () => {
  window.slideController = new SlideController();
});

document.addEventListener('fullscreenchange', () => {
  const fullscreenBtn = document.getElementById('fullscreenBtn');
  if (fullscreenBtn) {
    fullscreenBtn.textContent = document.fullscreenElement ? '⛶' : '⛶';
  }
});
