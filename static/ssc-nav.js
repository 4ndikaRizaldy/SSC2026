/**
 * SSC 2026 - Integrated Navigation Dock & Web Audio Utilities
 * SMKS PLUS NURUL HAKIM KEDIRI
 */

(function () {
  // === 1. WEB AUDIO SYNTHESIZER (No External Audio Files Needed) ===
  const SSCAudio = {
    ctx: null,
    muted: false,

    init() {
      if (!this.ctx) {
        const AudioContext = window.AudioContext || window.webkitAudioContext;
        if (AudioContext) {
          this.ctx = new AudioContext();
        }
      }
      if (this.ctx && this.ctx.state === 'suspended') {
        this.ctx.resume();
      }
    },

    playTone(freq, type = 'sine', duration = 0.15, gainVal = 0.15) {
      if (this.muted) return;
      try {
        this.init();
        if (!this.ctx) return;
        const osc = this.ctx.createOscillator();
        const gain = this.ctx.createGain();

        osc.type = type;
        osc.frequency.setValueAtTime(freq, this.ctx.currentTime);

        gain.gain.setValueAtTime(gainVal, this.ctx.currentTime);
        gain.gain.exponentialRampToValueAtTime(0.0001, this.ctx.currentTime + duration);

        osc.connect(gain);
        gain.connect(this.ctx.destination);

        osc.start();
        osc.stop(this.ctx.currentTime + duration);
      } catch (e) {
        console.warn('Audio tone error:', e);
      }
    },

    // Tombol klik halus
    playClick() {
      this.playTone(600, 'sine', 0.08, 0.1);
    },

    // Kartu flip
    playFlip() {
      this.playTone(400, 'triangle', 0.12, 0.15);
      setTimeout(() => this.playTone(650, 'sine', 0.15, 0.15), 60);
    },

    // Detik timer ticking
    playTick() {
      this.playTone(880, 'sine', 0.05, 0.08);
    },

    // Buzzer waktu habis
    playBuzzer() {
      if (this.muted) return;
      try {
        this.init();
        if (!this.ctx) return;
        const now = this.ctx.currentTime;
        const osc = this.ctx.createOscillator();
        const gain = this.ctx.createGain();

        osc.type = 'sawtooth';
        osc.frequency.setValueAtTime(220, now);
        osc.frequency.linearRampToValueAtTime(150, now + 1.2);

        gain.gain.setValueAtTime(0.3, now);
        gain.gain.exponentialRampToValueAtTime(0.0001, now + 1.2);

        osc.connect(gain);
        gain.connect(this.ctx.destination);

        osc.start();
        osc.stop(now + 1.2);
      } catch (e) {}
    },

    // Jawaban Benar / Sukses
    playSuccess() {
      if (this.muted) return;
      const notes = [523.25, 659.25, 783.99, 1046.50]; // C5, E5, G5, C6
      notes.forEach((freq, idx) => {
        setTimeout(() => {
          this.playTone(freq, 'triangle', 0.25, 0.15);
        }, idx * 100);
      });
    },

    // Fanfare Juara / Kemenangan
    playFanfare() {
      if (this.muted) return;
      const fanfare = [
        { f: 523.25, d: 0.15, t: 0 },
        { f: 523.25, d: 0.15, t: 150 },
        { f: 523.25, d: 0.15, t: 300 },
        { f: 659.25, d: 0.4, t: 450 },
        { f: 783.99, d: 0.6, t: 750 },
        { f: 1046.50, d: 1.0, t: 1100 }
      ];
      fanfare.forEach(item => {
        setTimeout(() => {
          this.playTone(item.f, 'sawtooth', item.d, 0.2);
        }, item.t);
      });
    }
  };

  window.SSCAudio = SSCAudio;

  // === 2. INJECT NAVIGATION DOCK ===
  function injectNavigation() {
    if (window.SSC_DISABLE_NAV) return;

    // Load shared CSS if not already present
    if (!document.getElementById('ssc-shared-css')) {
      const link = document.createElement('link');
      link.id = 'ssc-shared-css';
      link.rel = 'stylesheet';
      link.href = '/static/ssc-shared.css';
      document.head.appendChild(link);
    }

    // Determine current path
    const currentPath = window.location.pathname.toLowerCase();
    
    // Create Dock element
    const dock = document.createElement('nav');
    dock.className = 'ssc-nav-dock';
    dock.id = 'sscNavDock';
    dock.setAttribute('aria-label', 'Navigasi Sistem SSC 2026');

    const navLinks = [
      { href: '/index.html', icon: '🏠', label: 'Hub', match: ['/', '/index.html'] },
      { href: '/admin.html', icon: '🎛️', label: 'Admin', match: ['/admin.html'] },
      { href: '/leaderboard.html', icon: '📊', label: 'Leaderboard', match: ['/leaderboard.html'] },
      { href: '/timer.html', icon: '⏱️', label: 'Timer', match: ['/timer.html'] },
      { href: '/wordwall.html', icon: '🎯', label: 'Lucky No', match: ['/wordwall.html'] },
      { href: '/juara.html', icon: '🏆', label: 'Juara', match: ['/juara.html'] },
      { href: '/display.html', icon: '📺', label: 'Display', match: ['/display.html'] }
    ];

    let html = '';
    navLinks.forEach(link => {
      const isActive = link.match.some(m => currentPath === m || (m === '/index.html' && (currentPath === '' || currentPath === '/')));
      const activeClass = isActive ? 'active' : '';
      html += `
        <a href="${link.href}" class="ssc-nav-item ${activeClass}" title="${link.label}">
          <span>${link.icon}</span>
          <span>${link.label}</span>
        </a>
      `;
    });

    html += `
      <div class="ssc-nav-divider"></div>
      <button type="button" class="ssc-nav-btn-icon" id="sscNavFullscreenBtn" title="Toggle Layar Penuh">⛶</button>
    `;

    dock.innerHTML = html;
    document.body.appendChild(dock);

    // Fullscreen handler
    const fsBtn = document.getElementById('sscNavFullscreenBtn');
    if (fsBtn) {
      fsBtn.addEventListener('click', () => {
        SSCAudio.playClick();
        if (!document.fullscreenElement) {
          document.documentElement.requestFullscreen().catch(() => {});
        } else {
          if (document.exitFullscreen) document.exitFullscreen();
        }
      });
    }

    // Auto-minimize in projection/display screens after 3 seconds
    const isPresentationScreen = ['/display.html', '/leaderboard.html', '/juara.html', '/wordwall.html'].some(p => currentPath.includes(p));
    if (isPresentationScreen) {
      dock.classList.add('minimized');
      let hideTimeout;
      const wakeDock = () => {
        dock.classList.remove('minimized');
        clearTimeout(hideTimeout);
        hideTimeout = setTimeout(() => {
          dock.classList.add('minimized');
        }, 3500);
      };
      window.addEventListener('mousemove', wakeDock, { passive: true });
      window.addEventListener('touchstart', wakeDock, { passive: true });
    }
  }

  // Initialize on DOM ready
  if (document.readyState === 'loading') {
    document.addEventListener('DOMContentLoaded', injectNavigation);
  } else {
    injectNavigation();
  }

  // Unlock AudioContext on first user interaction
  const unlockAudio = () => {
    SSCAudio.init();
    window.removeEventListener('click', unlockAudio);
    window.removeEventListener('keydown', unlockAudio);
    window.removeEventListener('touchstart', unlockAudio);
  };
  window.addEventListener('click', unlockAudio, { once: true });
  window.addEventListener('keydown', unlockAudio, { once: true });
  window.addEventListener('touchstart', unlockAudio, { once: true });
})();
