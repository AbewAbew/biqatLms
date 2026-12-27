// Keep the Frappe login form, password reset, provider URL and redirect state.
(() => {
	const login = document.querySelector(".for-login");
	if (!login) return;
	const card = login.querySelector(".page-card");
	const google = login.querySelector(".btn-google");
	const submit = login.querySelector(".btn-login");
	if (!card || !submit) return;
	submit.textContent = "Staff sign-in";
	for (const link of document.querySelectorAll(".sign-up-message, .for-signup, .btn-login-option:not(.btn-google)"))
		link.remove();
	if (location.hash === "#signup") location.hash = "login";
	if (!google) return;
	const divider = login.querySelector(".login-divider");
	if (divider) divider.textContent = "Staff email and password";
	const student = document.createElement("div");
	student.className = "mb-3";
	google.classList.add("btn-block");
	student.append(google);
	const text = google.querySelector("img");
	google.replaceChildren(...(text ? [text] : []), " Continue with Google");
	if (new URLSearchParams(location.search).has("biqat_staff_email")) {
		const notice = document.createElement("p");
		notice.className = "text-muted text-center";
		notice.setAttribute("role", "alert");
		notice.textContent = "This email is used for staff access. Choose another Google account to study, or sign in as staff.";
		student.prepend(notice);
		const url = new URL(google.href);
		url.searchParams.set("prompt", "select_account");
		google.href = url.href;
	}
	card.prepend(student);
	if (divider) student.append(divider);
	login.querySelector(".social-logins")?.remove();
})();
