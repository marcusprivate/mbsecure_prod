/* Prototype-specific integration. Keep the articles and GLightbox bundle unmodified. */
(() => {
	const links = document.querySelectorAll('a.glightbox');
	if (!links.length || !window.GLightbox) return;

	// GLightbox reads data-alt on the link, not the nested picture.
	for (const link of links) link.dataset.alt = link.querySelector('img').alt;

	const viewer = GLightbox({
		selector: 'a.glightbox',
		touchNavigation: true,
		closeButton: true,
		svg: {
			close: '<svg aria-hidden="true" viewBox="0 0 24 24" fill="none" stroke="white" stroke-width="2" stroke-linecap="round"><path d="M5 5l14 14M19 5L5 19"/></svg>'
		}
	});

	let opener;
	function trapTab(event) {
		if (event.key !== 'Tab') return;
		event.preventDefault();
		event.stopPropagation();
		const buttons = [...event.currentTarget.querySelectorAll('.gbtn:not(.disabled):not(.glightbox-button-hidden)')];
		const current = buttons.indexOf(document.activeElement);
		const step = event.shiftKey ? -1 : 1;
		buttons[(current + step + buttons.length) % buttons.length].focus({preventScroll:true});
	}

	function markActiveSlide() {
		const active = viewer.getActiveSlide();
		const dialog = active.closest('.glightbox-container');
		for (const slide of dialog.querySelectorAll('.gslide')) {
			slide.setAttribute('aria-hidden', String(slide !== active));
		}
		for (const button of dialog.querySelectorAll('.gbtn')) {
			button.setAttribute('aria-disabled', String(button.classList.contains('disabled')));
		}
		if (document.activeElement.matches('.gbtn.disabled')) {
			dialog.querySelector('.gclose').focus({preventScroll:true});
		}
	}

	viewer.on('open', () => {
		opener = links[viewer.getActiveSlideIndex()];
		const dialog = viewer.getActiveSlide().closest('.glightbox-container');
		dialog.setAttribute('aria-modal','true');
		dialog.setAttribute('aria-label','Image viewer');
		dialog.addEventListener('keydown', trapTab);
		markActiveSlide();
		dialog.querySelector('.gclose').focus({preventScroll:true});
	});
	viewer.on('slide_changed', markActiveSlide);
	viewer.on('close', () => {
		opener.focus({preventScroll:true});
	});
})();
