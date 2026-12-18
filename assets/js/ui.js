const theme = document.querySelector('#theme');
const root = document.documentElement;
function sync() {
	const dark = root.dataset.theme === 'dark';
	theme.setAttribute('aria-pressed', String(dark));
	theme.title = dark ? 'Switch to light mode' : 'Switch to dark mode';
	theme.hidden = false;
}
theme.onclick = () => {
	root.dataset.theme = theme.getAttribute('aria-pressed') === 'true' ? 'light' : 'dark';
	try { localStorage.setItem('peil', root.dataset.theme); } catch { /* Storage may be disabled. */ }
	sync();
};
window.onpageshow = () => {
	try { root.dataset.theme = localStorage.getItem('peil') || ''; } catch { /* Storage may be disabled. */ }
	sync();
};
sync();
function locationMark() {
	for (const link of document.querySelectorAll('nav a[href^="/#"]')) {
		if (location.pathname === '/' && location.hash === link.hash) link.setAttribute('aria-current', 'location');
		else link.removeAttribute('aria-current');
	}
}
window.onhashchange = locationMark;
locationMark();

// Prism measures wrapped lines before web fonts have necessarily loaded.
window.addEventListener('load', async () => {
	const numbers = window.Prism?.plugins?.lineNumbers;
	if (!numbers) return;
	await document.fonts.ready;
	// A text-only zoom changes the code box without a window resize.
	const observer = window.ResizeObserver && new ResizeObserver(entries => {
		for (const {target} of entries) numbers.resize(target.parentElement);
	});
	document.querySelectorAll('pre.line-numbers > code').forEach(code => {
		numbers.resize(code.parentElement);
		if (observer) observer.observe(code);
	});
});
