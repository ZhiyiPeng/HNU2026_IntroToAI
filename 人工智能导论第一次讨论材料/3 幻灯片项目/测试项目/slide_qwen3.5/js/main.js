/**
 * 恋爱指南幻灯片 - 控制脚本
 * 功能：键盘翻页、全屏控制、触摸滑动、导航按钮
 */

class SlideController {
  constructor() {
    this.totalSlides = 14; // 总页数
    this.currentSlide = 1; // 当前页码
    this.slideNames = [
      '',
      '01-cover',
      '02-foreword',
      '03-stages',
      '04-swot',
      '05-self-improvement',
      '06-meeting',
      '07-ambiguous',
      '08-confirm',
      '09-nvc',
      '10-boundary',
      '11-love-languages',
      '12-crisis',
      '13-conclusion',
      '14-thanks'
    ];
    this.touchStartX = 0;
    this.touchEndX = 0;
    
    this.init();
  }

  init() {
    this.bindKeyboard();
    this.bindNavigation();
    this.bindTouch();
    this.updatePageIndicator();
    console.log('幻灯片控制器已初始化，共', this.totalSlides, '页');
  }

  /**
   * 键盘事件绑定
   * ← → : 翻页
   * F : 全屏
   * Home : 首页
   * End : 末页
   */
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
        case 'f':
        case 'F':
          e.preventDefault();
          this.toggleFullscreen();
          break;
        case 'Home':
          e.preventDefault();
          this.goToSlide(1);
          break;
        case 'End':
          e.preventDefault();
          this.goToSlide(this.totalSlides);
          break;
      }
    });
  }

  /**
   * 导航按钮绑定
   */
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

  /**
   * 触摸滑动绑定（移动端）
   */
  bindTouch() {
    const container = document.querySelector('.presentation-container');
    
    if (container) {
      container.addEventListener('touchstart', (e) => {
        this.touchStartX = e.touches[0].clientX;
      }, { passive: true });

      container.addEventListener('touchmove', (e) => {
        this.touchEndX = e.touches[0].clientX;
      }, { passive: true });

      container.addEventListener('touchend', () => {
        this.handleSwipe();
      });
    }
  }

  /**
   * 处理滑动手势
   */
  handleSwipe() {
    const threshold = 50; // 最小滑动距离
    const diff = this.touchStartX - this.touchEndX;

    if (Math.abs(diff) > threshold) {
      if (diff > 0) {
        // 向左滑动，下一页
        this.nextSlide();
      } else {
        // 向右滑动，上一页
        this.prevSlide();
      }
    }
  }

  /**
   * 跳转到指定页
   * @param {number} num - 页码
   */
  goToSlide(num) {
    if (num < 1) num = 1;
    if (num > this.totalSlides) num = this.totalSlides;

    if (num === this.currentSlide) return;

    const iframe = document.getElementById('slideFrame');
    if (iframe) {
      // 添加过渡动画
      iframe.style.opacity = '0';
      iframe.style.transform = 'scale(0.98)';
      
      setTimeout(() => {
        iframe.src = `slides/${this.slideNames[num]}.html`;
        iframe.onload = () => {
          iframe.style.opacity = '1';
          iframe.style.transform = 'scale(1)';
        };
      }, 200);

      this.currentSlide = num;
      this.updatePageIndicator();
      this.updateButtons();
    }
  }

  /**
   * 下一页
   */
  nextSlide() {
    if (this.currentSlide < this.totalSlides) {
      this.goToSlide(this.currentSlide + 1);
    }
  }

  /**
   * 上一页
   */
  prevSlide() {
    if (this.currentSlide > 1) {
      this.goToSlide(this.currentSlide - 1);
    }
  }

  /**
   * 切换全屏
   */
  toggleFullscreen() {
    const container = document.querySelector('.presentation-container');
    
    if (!document.fullscreenElement) {
      if (container) {
        container.requestFullscreen().catch(err => {
          console.log('全屏模式启用失败:', err);
        });
      }
    } else {
      document.exitFullscreen().catch(err => {
        console.log('全屏模式退出失败:', err);
      });
    }
  }

  /**
   * 更新页码指示器
   */
  updatePageIndicator() {
    const indicator = document.getElementById('pageIndicator');
    if (indicator) {
      indicator.textContent = `${this.currentSlide} / ${this.totalSlides}`;
    }
  }

  /**
   * 更新按钮状态
   */
  updateButtons() {
    const prevBtn = document.getElementById('prevBtn');
    const nextBtn = document.getElementById('nextBtn');

    if (prevBtn) {
      prevBtn.disabled = this.currentSlide === 1;
      prevBtn.style.opacity = this.currentSlide === 1 ? '0.5' : '1';
      prevBtn.style.cursor = this.currentSlide === 1 ? 'not-allowed' : 'pointer';
    }

    if (nextBtn) {
      nextBtn.disabled = this.currentSlide === this.totalSlides;
      nextBtn.style.opacity = this.currentSlide === this.totalSlides ? '0.5' : '1';
      nextBtn.style.cursor = this.currentSlide === this.totalSlides ? 'not-allowed' : 'pointer';
    }
  }
}

// 页面加载完成后初始化
document.addEventListener('DOMContentLoaded', () => {
  window.slideController = new SlideController();
});
