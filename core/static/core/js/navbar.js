// Stabilize dropdown hover behavior and add keyboard support.
(function () {
	if (typeof window === 'undefined') return;
	document.addEventListener('DOMContentLoaded', function () {
		const DROPDOWN_CLOSE_DELAY = 180; // ms
		const dropdowns = Array.from(document.querySelectorAll('.dropdown'));

		dropdowns.forEach((dd) => {
			let closeTimer = null;

			function open() {
				clearTimeout(closeTimer);
				dd.classList.add('open');
			}

			function scheduleClose() {
				clearTimeout(closeTimer);
				closeTimer = setTimeout(() => dd.classList.remove('open'), DROPDOWN_CLOSE_DELAY);
			}

			dd.addEventListener('pointerenter', open);
			dd.addEventListener('pointerleave', scheduleClose);

			// Keyboard accessibility: open on focus within, close on focus out
			dd.addEventListener('focusin', open);
			dd.addEventListener('focusout', function (e) {
				// if focus remains inside, don't close
				if (dd.contains(e.relatedTarget)) return;
				scheduleClose();
			});
		});
	});
})();
