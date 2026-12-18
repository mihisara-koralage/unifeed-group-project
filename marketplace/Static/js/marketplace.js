(function () {
  var MAX_BYTES = 5 * 1024 * 1024;

  // Gallery: click a thumbnail to change the main photo
  document.querySelectorAll('[data-gallery]').forEach(function (g) {
    var main = g.querySelector('[data-gallery-main]');
    var thumbs = g.querySelectorAll('[data-gallery-thumb]');
    thumbs.forEach(function (t) {
      t.addEventListener('click', function () {
        main.src = t.dataset.full;
        thumbs.forEach(function (x) { x.classList.remove('is-active'); });
        t.classList.add('is-active');
      });
    });
  });

  // Confirm before submitting forms that have data-confirm
  document.querySelectorAll('form[data-confirm]').forEach(function (f) {
    f.addEventListener('submit', function (e) {
      if (!window.confirm(f.dataset.confirm)) e.preventDefault();
    });
  });

  // Photo inputs: preview + friendly size/type check (server must still validate)
  document.querySelectorAll('.mp-photo input[type=file]').forEach(function (input) {
    var box = input.closest('.mp-photo');
    var img = box.querySelector('.mp-photo__preview');
    var msg = box.querySelector('[data-photo-msg]');
    input.addEventListener('change', function () {
      var file = input.files[0];
      msg.textContent = '';
      img.hidden = true;
      if (!file) return;
      if (file.type.indexOf('image/') !== 0) {
        msg.textContent = 'Please choose an image file.'; input.value = ''; return;
      }
      if (file.size > MAX_BYTES) {
        msg.textContent = 'Image is larger than 5 MB.'; input.value = ''; return;
      }
      img.src = URL.createObjectURL(file);
      img.hidden = false;
    });
  });
})();