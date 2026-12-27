// Loaded after lms_customizations.js. Only the server decides which views are available.
(() => {
	const root = "/api/method/biqat_lms.workspaces";
	const call = (method, args = {}) => apiCall(method, args, root);
	const el = (tag, text = "", cls = "") => createTextElement(tag, text, cls);
	const href = (label, path) => {
		const a = el("a", label, "biqat-button");
		a.href = path;
		return a;
	};
	function button(label, fn, solid = false) {
		const b = el("button", label, "biqat-button" + (solid ? " biqat-button-solid" : ""));
		b.type = "button";
		b.onclick = async () => {
			b.disabled = true;
			try {
				await fn();
			} catch (e) {
				window.alert(e.message);
			} finally {
				b.disabled = false;
			}
		};
		return b;
	}
	function row(parent, title, detail, ...actions) {
		const r = el("div", "", "bq-row");
		const group = el("div");
		group.append(el("strong", title));
		if (detail) group.append(el("p", detail));
		r.append(group, ...actions);
		parent.append(r);
	}
	function metrics(parent, values) {
		const grid = el("div", "", "bq-metrics");
		for (const [label, value] of Object.entries(values)) {
			const item = el("div");
			item.append(el("strong", String(value)), el("p", label));
			grid.append(item);
		}
		parent.append(grid);
	}
	function finance(parent, data) {
		const panel = el("section");
		parent.append(el("h2", "Payment reconciliation"));
		parent.append(
			el(
				"p",
				"Match received payments to your bank or cash register. Marking a payment reconciled records your check and leaves enrollment unchanged.",
			),
		);
		parent.append(panel);
		let page = 0,
			filter = "all";
		async function load(start = 0, state = filter) {
			const result = await call("payments", { state, start });
			if (!panel.isConnected) return;
			page = start;
			filter = state;
			draw(result);
		}
		function draw(result) {
			panel.replaceChildren();
			metrics(panel, { "Received payments": result.received, "Awaiting payment": result.pending });
			const controls = el("div", "", "bq-actions");
			for (const state of ["all", "received", "pending"])
				controls.append(
					button(
						state[0].toUpperCase() + state.slice(1),
						() => load(0, state),
						state === filter,
					),
				);
			panel.append(controls);
			if (!result.rows.length)
				panel.append(
					el(
						"p",
						filter === "all"
							? "No payments have been recorded yet."
							: "No matching payments.",
					),
				);
			for (const r of result.rows) {
				const actions = [];
				if (r.payment_received && !r.own && !r.biqat_checked_by) {
					actions.push(
						button("Mark reconciled", async () => {
							if (
								!confirm(
									"Have you matched " +
										r.name +
										" against the settlement record? This will record your check without changing enrollment.",
								)
							)
								return;
							await call("reconcile", { payment: r.name });
							await load(page);
						}),
					);
				}
				const status = r.biqat_checked_by
					? "Checked by " + r.biqat_checked_by + " on " + r.biqat_checked_on
					: r.payment_received
						? "Received"
						: "Pending";
				const seat = r.enrolled == null ? "" : r.enrolled ? " · Enrolled" : " · No enrollment";
				row(
					panel,
					r.currency + " " + r.amount + " · " + r.member,
					[
						r.creation.slice(0, 10),
						r.name,
						r.payment_id,
						r.payment_for_document,
						status + seat,
					]
						.filter(Boolean)
						.join(" · "),
					...actions,
				);
			}
			const nav = el("div", "", "bq-actions");
			if (page) nav.append(button("Previous", () => load(page - 20)));
			if (page + 20 < result.total) nav.append(button("Next", () => load(page + 20)));
			panel.append(nav);
		}
		draw(data);
	}
	async function feedback() {
		const records = await call("my_feedback");
		const dialog = el("dialog", "", "bq-feedback");
		const close = button("Close", () => dialog.close());
		dialog.append(close, el("h2", "My feedback"));
		if (!records.length) dialog.append(el("p", "No submitted assignments or written answers yet."));
		for (const r of records) {
			row(
				dialog,
				r.title + " · " + (r.status === "Not Graded" ? "Awaiting review" : r.status),
				[r.submitted.slice(0, 10), r.feedback].filter(Boolean).join(" · "),
			);
		}
		dialog.onclose = () => dialog.remove();
		document.body.append(dialog);
		dialog.showModal();
	}
	function render(dashboard, data, heading) {
		const base = getLmsBasePath(),
			current = data.workspace;
		const course = (c) => href("Review course", base + "/courses/" + encodeURIComponent(c.name));
		const key = workspaceKey(data.user);
		const parent = dashboard.parentElement;
		let request = 0;
		async function switchTo(workspace) {
			const seq = ++request;
			const next = await apiCall(
				"get_home_dashboard",
				{ workspace },
				"/api/method/biqat_lms.home_dashboard",
			);
			if (seq !== request || !dashboard.isConnected || !isLmsHomePath()) return;

			sessionStorage.setItem(key, next.workspace);
			render(dashboard, next, heading);
		}
		const review = (c, action) => async () => {
			if (action === "publish" && !confirm("Publish " + c.title + " for learners?")) return;
			await call("review_course", { course: c.name, action });
			await switchTo(current);
		};
		dashboard.replaceChildren();
		dashboard.dataset.workspace = current;
		const bar = el("nav", "", "bq-actions");
		bar.setAttribute("aria-label", "Workspace");
		if (data.options.length > 1) {
			for (const name of data.options) {
				const choice = button(name, () => switchTo(name), name === current);
				choice.setAttribute("aria-pressed", String(name === current));
				bar.append(choice);
			}
		}
		const area = el("section", "", "bq-area");
		const actions = el("div", "", "bq-actions");
		if (current === "Learning") {
			renderStudentHomeDashboard(dashboard, data, heading);
			actions.append(button("My feedback", feedback));
			if (data.options.length > 1) {
				for (const c of data.learning)
					row(
						area,
						c.title,
						Number(c.progress || 0).toFixed(0) + "% complete",
						href("Open course", base + "/courses/" + encodeURIComponent(c.name)),
					);
			}
		} else {
			area.append(el("h1", current + " · " + data.full_name));
			if (current === "Administration") {
				metrics(area, {
					"Active accounts": data.users,
					Courses: data.courses,
					"Teaching assignments": data.assignments,
					Payments: data.payments,
				});
				actions.append(
					window.biqatOpenUsers && !window.matchMedia("(max-width: 639px)").matches
						? button("Manage users", window.biqatOpenUsers)
						: href("Manage users", "/app/user"),
					href("Teaching assignments", "/app/biqat-teaching-assignment"),
					button("Instructor profiles", openInstructorManager),
					href("Settings", "/app/lms-settings"),
					href("Statistics", base + "/statistics"),
				);
			}
			if (current === "Academic") {
				metrics(area, {
					"Awaiting review": data.reviews.length,
					"Grading items": data.pending,
					"Published batches": data.batches,
				});
				actions.append(
					...(data.options.includes("Administration") ? [href("Grading", base + "/grading")] : []),
					href("Courses", base + "/courses"),
					href("Batches", base + "/batches"),
				);
				area.append(el("h2", "Course reviews"));
				if (!data.reviews.length) area.append(el("p", "No courses awaiting publication."));
				for (const c of data.reviews)
					row(
						area,
						c.title,
						"Under review",
						course(c),
						button("Return to author", review(c, "return")),
						button("Approve and publish", review(c, "publish"), true),
					);
			}
			if (current === "Academic" && data.outstanding.length) {
				area.append(el("h2", "Awaiting grading"));
				for (const item of data.outstanding)
					row(area, item.title, item.teachers.join(", ") || "No assigned grader", el("strong", String(item.count)));
			}
			if (current === "Teaching") {
				if (data.pending != null)
					actions.append(href("Grading (" + data.pending + ")", base + "/grading"));
				if (data.can_create) actions.append(button("New course", () => window.dispatchEvent(new Event("biqat-new-course"))));
				area.append(el("h2", "My courses"));
				if (!data.courses.length) area.append(el("p", "No assigned courses yet."));
				for (const c of data.courses) {
					const links = [];
					if (c.pending != null)
						links.push(href("Grading (" + c.pending + ")", base + "/grading?course=" + encodeURIComponent(c.name)));
					if (c.editor || c.published)
						links.push(
							href(
								c.editor ? "Manage course" : "Open course",
								base + "/courses/" + encodeURIComponent(c.name),
							),
						);
					if (c.editor && !c.published && c.status !== "Under Review")
						links.push(button("Submit for review", review(c, "submit")));
					row(
						area,
						c.title,
						[c.published ? "Published" : c.biqat_changes_requested ? "Changes requested" : c.status || "Draft", ...c.groups].join(" · "),
						...links,
					);
				}
				if (data.classes.length) area.append(el("h2", "Upcoming classes"));
				for (const c of data.classes)
					row(
						area,
						c.title,
						[c.date, c.time, c.timezone].join(" · "),
						href("View batch", base + "/batches/" + encodeURIComponent(c.batch_name)),
					);
			}
			if (current === "Finance") finance(area, data);
		}
		if (actions.childElementCount) area.insertBefore(actions, area.querySelector("h2"));
		dashboard.prepend(bar);
		dashboard.append(area);
		parent.classList.toggle(
			"bq-work-mode",
			current !== "Administration" &&
				(current !== "Learning" ||
					data.options.includes("Administration") ||
					data.options.includes("Academic") ||
					data.native_staff),
		);
		heading?.classList.add("biqat-home-native-heading-hidden");
		dashboard.hidden = false;
		dashboard.dataset.state = "ready";
	}
	window.biqatRenderWorkspace = render;
})();
