/* 대구횟집 (Daegu Seafood) — 보조 스크립트
   JS가 없어도 모든 정보·메뉴·가격은 HTML에 그대로 들어 있습니다.
   이 파일은 ① 메뉴 카테고리 필터 ② 사진 크게 보기 두 가지만 담당합니다. */

(function () {
  'use strict';

  /* ① 메뉴 카테고리 필터 ------------------------------------------------ */
  var tabs = document.querySelectorAll('.cat-tab');
  var items = document.querySelectorAll('#menuGrid .menu-item');

  function selectCategory(category) {
    tabs.forEach(function (tab) {
      var isActive = tab.dataset.cat === category;
      tab.classList.toggle('active', isActive);
      tab.setAttribute('aria-pressed', isActive ? 'true' : 'false');
    });
    items.forEach(function (item) {
      item.hidden = !(category === 'all' || item.dataset.cat === category);
    });
  }

  tabs.forEach(function (tab) {
    tab.addEventListener('click', function () {
      selectCategory(tab.dataset.cat);
    });
  });

  /* ② 사진 크게 보기 ---------------------------------------------------- */
  var links = document.querySelectorAll('.gallery-link');
  if (!links.length) return;

  var box = document.createElement('div');
  box.className = 'lightbox';
  box.hidden = true;
  box.setAttribute('role', 'dialog');
  box.setAttribute('aria-modal', 'true');
  box.innerHTML = '<button class="lightbox-close" type="button" aria-label="Close">&times;</button><img alt="">';
  document.body.appendChild(box);

  var picture = box.querySelector('img');
  var closeButton = box.querySelector('.lightbox-close');

  function close() {
    box.hidden = true;
    picture.removeAttribute('src');
    document.body.classList.remove('lightbox-open');
  }

  function open(href, alt) {
    picture.src = href;
    picture.alt = alt || '';
    box.hidden = false;
    document.body.classList.add('lightbox-open');
    closeButton.focus();
  }

  links.forEach(function (link) {
    link.addEventListener('click', function (event) {
      var image = link.querySelector('img');
      event.preventDefault();
      open(link.getAttribute('href'), image ? image.alt : '');
    });
  });

  box.addEventListener('click', function (event) {
    if (event.target === box || event.target === closeButton) close();
  });

  document.addEventListener('keydown', function (event) {
    if (event.key === 'Escape' && !box.hidden) close();
  });
})();
