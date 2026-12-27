<template>
	<LayoutHeader>
		<template #left-header>
			<Button v-if="selected" icon-left="arrow-left" @click="selected = null">{{
				__('Back')
			}}</Button>
			<h1 class="text-lg font-semibold text-ink-gray-9">{{ __('Grading') }}</h1>
		</template>
		<template #right-header>
			<label
				v-if="context.kind === 'instructor'"
				class="flex items-center gap-2 text-sm text-ink-gray-7"
			>
				<input
					type="checkbox"
					:checked="!!context.notify_on_submission"
					@change="toggleMail"
				/>
				{{ __('Daily email summary') }}
			</label>
		</template>
	</LayoutHeader>
	<main class="mx-auto max-w-5xl space-y-5 p-4 sm:p-6 text-ink-gray-9">
		<p v-if="error" role="alert" class="text-ink-red-4">{{ error }}</p>
		<template v-if="!selected">
			<div class="flex flex-wrap gap-2">
				<Button
					v-for="tab in ['pending', 'graded']"
					:key="tab"
					:variant="status === tab ? 'solid' : 'outline'"
					@click="status = tab"
				>
					{{ tab === 'pending' ? __('Pending') : __('Graded') }}
				</Button>
			</div>
			<div class="grid gap-3 sm:grid-cols-3">
				<FormControl
					type="select"
					:label="__('Course')"
					:options="courses"
					v-model="course"
				/>
				<FormControl type="select" :label="__('Type')" :options="types" v-model="kind" />
				<FormControl
					:label="__('Search')"
					:placeholder="__('Student or title')"
					v-model="search"
				/>
			</div>
			<p v-if="loading" role="status">{{ __('Loading…') }}</p>
			<p v-else-if="!rows.length && !error" class="text-ink-gray-6">
				{{
					status === 'pending'
						? __('No submissions awaiting review.')
						: __('No graded submissions found.')
				}}
			</p>
			<div v-else class="divide-y rounded-lg border">
				<button
					v-for="row in rows"
					:key="row.id"
					class="flex w-full items-center justify-between gap-4 p-4 text-left hover:bg-surface-gray-2"
					@click="open(row)"
				>
					<div class="min-w-0 space-y-2">
						<div class="flex items-center gap-2 text-sm text-ink-gray-6">
							<Badge>{{
								row.kind === 'quiz' ? __('Quiz') : __('Assignment')
							}}</Badge>
							{{ row.course_title }}
						</div>
						<div class="text-base font-medium">{{ row.title }}</div>
						<div class="text-sm text-ink-gray-6">
							{{ row.learner }} · {{ row.submitted.slice(0, 10) }}
						</div>
					</div>
					<div class="flex shrink-0 items-center gap-2 text-sm">
						<span>{{
							row.remaining ? row.remaining + ' ' + __('left') : __('Review')
						}}</span>
						<span class="lucide-chevron-right size-4" />
					</div>
				</button>
			</div>
			<Button v-if="more" @click="load(true)">{{ __('Load more') }}</Button>
		</template>
		<template v-else>
			<div class="space-y-2">
				<p class="text-sm text-ink-gray-6">
					{{ selected.course_title }} · {{ selected.learner }}
				</p>
				<h2 class="text-xl font-semibold">{{ selected.title }}</h2>
			</div>
			<FormControl
				v-if="context.can_attribute"
				type="select"
				:label="__('On behalf of')"
				:options="credits"
				v-model="credit"
			/>
			<article
				v-for="(item, index) in selected.answers"
				:key="item.id"
				class="space-y-4 rounded-lg border p-4 sm:p-6"
			>
				<div class="flex items-center justify-between">
					<h3 class="font-semibold">
						{{
							selected.kind === 'quiz'
								? __('Question') + ' ' + (index + 1)
								: __('Assignment')
						}}
					</h3>
					<Badge v-if="item.saved" theme="green">{{ __('Saved') }}</Badge>
				</div>
				<div
					class="prose max-w-none break-words text-ink-gray-8"
					v-html="sanitizeHTML(item.prompt || '')"
				/>
				<div class="space-y-3 rounded-lg bg-surface-gray-2 p-4">
					<p class="text-sm font-medium text-ink-gray-7">{{ __('Student response') }}</p>
					<div
						class="prose max-w-none whitespace-pre-wrap break-words text-ink-gray-9"
						v-html="sanitizeHTML(item.answer || '')"
					/>
					<a
						v-if="attachment"
						:href="attachment"
						class="underline"
						target="_blank"
						rel="noopener"
						>{{ __('Open submitted file') }}</a
					>
				</div>
				<FormControl
					type="textarea"
					:label="__('Feedback')"
					v-model="item.feedback"
					@update:modelValue="item.saved = false"
				/>
				<div class="flex flex-wrap items-end justify-between gap-3">
					<FormControl
						v-if="selected.kind === 'quiz'"
						type="number"
						:label="__('Marks') + ' / ' + item.marks_out_of"
						:min="0"
						:max="item.marks_out_of"
						v-model="item.marks"
						@update:modelValue="item.saved = false"
					/>
					<FormControl
						v-else
						type="select"
						:label="__('Decision')"
						:options="decisions"
						v-model="item.status"
						@update:modelValue="item.saved = false"
					/>
					<Button variant="solid" :disabled="saving || item.saved" @click="save(item)">{{
						__('Save grade')
					}}</Button>
				</div>
			</article>
		</template>
	</main>
</template>

<script setup>
import { computed, onMounted, onUnmounted, ref, watch } from 'vue'
import { useRoute } from 'vue-router'
import { Badge, Button, FormControl, call, toast } from 'frappe-ui'
import LayoutHeader from '@/components/Layouts/LayoutHeader.vue'
import { cleanError, sanitizeHTML } from '@/utils'

const route = useRoute()
const course = ref(route.query.course || '')
const kind = ref('')
const status = ref('pending')
const search = ref('')
const context = ref({})
const selected = ref(null)
const credit = ref('')
const rows = ref([])
const more = ref(false)
const loading = ref(true)
const saving = ref(false)
const error = ref('')
const courses = ref([{ label: __('All courses'), value: '' }])
const types = [
	{ label: __('All types'), value: '' },
	{ label: __('Assignments'), value: 'assignment' },
	{ label: __('Quizzes'), value: 'quiz' },
]
const decisions = [
	{ label: __('Select a decision'), value: '' },
	...['Pass', 'Fail', 'Not Applicable'].map((value) => ({ label: __(value), value })),
]
const credits = computed(() => [
	{ label: __('Course instructor'), value: '' },
	...(context.value.instructors || []).map((i) => ({ value: i.name, label: i.full_name })),
])
const attachment = computed(() => {
	const path = selected.value?.attachment || ''
	if (path.startsWith('/private/files/'))
		return (
			'/api/method/biqat_lms.grading.download_assignment?submission=' +
			encodeURIComponent(selected.value.id)
		)
	return path.startsWith('/files/') ? path : null
})
const api = (method, args = {}) => call('biqat_lms.grading.' + method, args)
const message = (e) => cleanError(e.messages?.[0] || e.message || __('Unable to load grading'))
let seq = 0,
	timer
async function load(append = false) {
	const id = ++seq
	loading.value = true
	error.value = ''
	try {
		const data = await api('list_gradings', {
			course: course.value,
			kind: kind.value,
			status: status.value,
			search: search.value,
			start: append ? rows.value.length : 0,
		})
		if (id !== seq) return
		rows.value = append ? rows.value.concat(data.rows) : data.rows
		more.value = data.has_more
	} catch (e) {
		if (id === seq) {
			rows.value = []
			error.value = message(e)
		}
	} finally {
		if (id === seq) loading.value = false
	}
}
watch([course, kind, status], () => load())
watch(search, () => {
	clearTimeout(timer)
	timer = setTimeout(() => load(), 300)
})
watch(
	() => route.query.course,
	(value) => {
		selected.value = null
		course.value = value || ''
	},
)
onUnmounted(() => clearTimeout(timer))
onMounted(async () => {
	try {
		context.value = (await api('get_grading_context')) || {}
		const filters = await api('get_grading_filters')
		courses.value.push(...filters.courses.map((c) => ({ label: c.title, value: c.name })))
		await load()
	} catch (e) {
		error.value = message(e)
		loading.value = false
	}
})
function open(row) {
	selected.value = {
		...row,
		answers: (row.answers || [row]).map((a) => ({
			...a,
			feedback: a.feedback || '',
			status: a.status === 'Not Graded' ? '' : a.status,
		})),
	}
	credit.value = row.attributed_instructor || ''
}
async function toggleMail(event) {
	const input = event.target
	try {
		context.value.notify_on_submission = (
			await api('set_my_notification_preference', { enabled: Number(input.checked) })
		).notify_on_submission
	} catch (e) {
		input.checked = !input.checked
		toast.error(message(e))
	}
}
async function save(item) {
	const quiz = selected.value.kind === 'quiz'
	if (
		quiz &&
		(!/^\d+$/.test(String(item.marks)) || Number(item.marks) > Number(item.marks_out_of))
	)
		return toast.error(__('Enter a whole number within the mark range.'))
	if (!quiz && !item.status) return toast.error(__('Select a decision first.'))
	saving.value = true
	try {
		const args = quiz
			? { quiz_result: item.id, marks: Number(item.marks), feedback: item.feedback }
			: { submission: item.id, status: item.status, comments: item.feedback }
		if (credit.value) args.attributed_to = credit.value
		await api(quiz ? 'grade_quiz_answer' : 'grade_assignment_submission', args)
		item.saved = true
		toast.success(__('Grade saved'))
		await load()
		window.dispatchEvent(new Event('biqat-graded'))
	} catch (e) {
		toast.error(message(e))
	} finally {
		saving.value = false
	}
}
</script>
