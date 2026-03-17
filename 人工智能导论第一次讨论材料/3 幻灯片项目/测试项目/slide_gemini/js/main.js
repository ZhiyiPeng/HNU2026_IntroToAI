class SlideController {
  constructor() {
    this.slides = [
      '', // 占位，让索引从1开始
      '01-cover.html',
      '02-foreword.html',
      '03-preparation.html',
      '04-encounter.html'
    ];
    this.totalSlides = this.slides.length - 1;
    this.currentSlide = 1;

    this.init();
  }

  init() {
    this.bindKeyboard();
    this.bindNavigation();
    
    // 初始化指示器
    this.updateIndicator();
  }

  bindKeyboard() {
    document.addEventListener('keydown', (e) => {
      switch(e.key) {
        case 'ArrowRight':
        case 'ArrowDown':
        case 'PageDown':
          this.nextSlide();
          break;
        case 'ArrowLeft':
        case 'ArrowUp':
        case 'PageUp':
          this.prevSlide();
          break;
        case 'f':
        case 'F':
          this.toggleFullscreen();
          break;
        case 'Home':
          this.goToSlide(1);
          break;
        case 'End':
          this.goToSlide(this.totalSlides);
          break;
      }
    });
  }

  bindNavigation() {
    document.getElementById('prevBtn').addEventListener('click', () => this.prevSlide());
    document.getElementById('nextBtn').addEventListener('click', () => this.nextSlide());
    document.getElementById('fullscreenBtn').addEventListener('click', () => this.toggleFullscreen());
  }

  updateIndicator() {
    document.getElementById('pageIndicator').innerText = `${this.currentSlide} / ${this.totalSlides}`;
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

  goToSlide(num) {
    if (num < 1 || num > this.totalSlides) return;
    this.currentSlide = num;
    const iframe = document.getElementById('slideFrame');
    
    // 渐出过渡
    iframe.style.opacity = '0';
    setTimeout(() => {
      iframe.src = `slides/${this.slides[num]}`;
      iframe.onload = () => {
        iframe.style.opacity = '1';
        this.updateIndicator();
      };
    }, 200);
  }

  toggleFullscreen() {
    const elem = document.documentElement;
    if (!document.fullscreenElement) {
      if (elem.requestFullscreen) {
        elem.requestFullscreen();
      } else if (elem.webkitRequestFullscreen) {
        elem.webkitRequestFullscreen();
      } else if (elem.msRequestFullscreen) {
        elem.msRequestFullscreen();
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
  new SlideController();
});
