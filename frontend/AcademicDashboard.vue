<template>
	<section class="space-y-6 text-base text-ink-gray-9">
		<div class="grid grid-cols-2 gap-3 lg:grid-cols-4">
			<div
				v-for="card in cards"
				:key="card.label"
				class="rounded-lg border bg-surface-elevation-1 p-4"
			>
				<div class="text-sm text-ink-gray-7">{{ card.label }}</div>
				<div class="mt-2 text-xl font-semibold tabular-nums">{{ card.value }}</div>
			</div>
		</div>
		<div class="flex flex-wrap gap-2">
			<Button variant="outline" @click="router.push({ name: 'Courses' })">{{
				__('Courses')
			}}</Button>
			<Button variant="outline" @click="router.push({ name: 'Batches' })">{{
				__('Batches')
			}}</Button>
			<Button
				v-if="data.options.includes('Administration')"
				variant="outline"
				@click="router.push({ name: 'Grading' })"
				>{{ __('Grading') }}</Button
			>
		</div>
		<section>
			<h2>{{ __('Course reviews') }}</h2>
			<div
				v-if="!data.reviews.length"
				class="rounded-lg border px-4 py-6 text-center text-ink-gray-6"
			>
				{{ __('No courses awaiting approval.') }}
			</div>
			<div v-else class="divide-y rounded-lg border">
				<div
					v-for="course in data.reviews"
					:key="course.name"
					class="flex flex-wrap items-center justify-between gap-3 p-4"
				>
					<div class="min-w-0 space-y-1 break-words">
						<div class="font-medium">{{ course.title }}</div>
						<div class="flex flex-wrap gap-x-2 gap-y-1 text-sm text-ink-gray-6">
							<span>{{ course.instructors?.join(', ') || __('No instructor assigned') }}</span>
							<span aria-hidden="true">·</span>
							<span v-if="course.submitted_at">
								{{ __('Submitted') }}
								<time :datetime="course.submitted_at.slice(0, 10)">{{ displayDate(course.submitted_at) }}</time>
							</span>
							<span v-else>{{ __('Submission date unavailable') }}</span>
						</div>
					</div>
					<div class="flex flex-wrap gap-2">
						<Button
							variant="outline"
							@click="
								router.push({
									name: 'CourseDetail',
									params: { courseName: course.name },
								})
							"
							>{{ __('View course') }}</Button
						>
						<Button :disabled="busy" @click="decide(course, 'return')">{{
							__('Return to instructor')
						}}</Button>
						<Button
							:disabled="busy"
							variant="solid"
							@click="confirmPublication(course)"
							>{{ __('Approve and publish') }}</Button
						>
					</div>
				</div>
			</div>
		</section>
		<section>
			<h2>{{ __('Grading oversight') }}</h2>
			<div
				v-if="!data.outstanding.length"
				class="rounded-lg border px-4 py-6 text-center text-ink-gray-6"
			>
				{{ __('No submissions awaiting grading.') }}
			</div>
			<ListView
				v-else
				:columns="columns"
				:rows="rows"
				row-key="id"
				:options="{ selectable: false, rowHeight: 64 }"
			>
				<template #cell="{ column, row }">
					<div v-if="column.key === 'title'" class="space-y-1">
						<div class="truncate font-medium" :title="row.title">{{ row.title }}</div>
						<div v-if="row.batch" class="truncate text-sm text-ink-gray-6">
							{{ row.batch }}
						</div>
					</div>
					<template v-else-if="column.key === 'teachers'">
						<div
							v-if="row.teachers.length"
							class="truncate"
							:title="row.teachers.join(', ')"
						>
							{{ row.teachers.join(', ') }}
						</div>
						<Badge v-else theme="orange">{{ __('Unassigned') }}</Badge>
					</template>
					<Badge v-else-if="column.key === 'count'">{{ row.count }}</Badge>
					<span v-else>{{ row.oldest }}</span>
				</template>
			</ListView>
		</section>
		<Dialog v-model:open="confirming" :title="__('Approve and publish')" size="sm">
			{{ __('Publish this course for learners?') }}
			<div class="mt-2 font-medium">{{ selected?.title }}</div>
			<template #actions>
				<div class="flex justify-end gap-2">
					<Button @click="confirming = false">{{ __('Cancel') }}</Button>
					<Button
						variant="solid"
						:loading="busy"
						@click="decide(selected, 'publish')"
						>{{ __('Publish') }}</Button
					>
				</div>
			</template>
		</Dialog>
	</section>
</template>
<script setup>
import { computed, ref } from 'vue'
import { useRouter } from 'vue-router'
import { Badge, Button, Dialog, ListView, toast } from 'frappe-ui'

const props = defineProps({ data: Object, review: Function })
const router = useRouter()
const confirming = ref(false)
const selected = ref(null)
const busy = ref(false)
const cards = computed(() => [
	{ label: __('Courses awaiting approval'), value: props.data.reviews.length },
	{ label: __('Published courses'), value: props.data.published_courses },
	{ label: __('Pending grading'), value: props.data.pending },
	{ label: __('Active batches'), value: props.data.batches },
])
const columns = [
	{ key: 'title', label: __('Course'), width: 'minmax(180px, 2fr)' },
	{ key: 'teachers', label: __('Responsible instructor'), width: 'minmax(180px, 2fr)' },
	{ key: 'count', label: __('Pending'), width: '95px' },
	{ key: 'oldest', label: __('Oldest submission'), width: '155px' },
]
function displayDate(value) {
	return new Date(value.slice(0, 10) + 'T12:00:00').toLocaleDateString('en-GB', {
		day: 'numeric',
		month: 'short',
		year: 'numeric',
	})
}
const rows = computed(() =>
	props.data.outstanding.map((row, id) => ({ ...row, id, oldest: displayDate(row.oldest) })),
)
function confirmPublication(course) {
	selected.value = course
	confirming.value = true
}
async function decide(course, action) {
	if (busy.value) return
	busy.value = true
	try {
		await props.review(course, action)
		confirming.value = false
	} catch (error) {
		toast.error(error.message || __('Unable to update the course.'))
	} finally {
		busy.value = false
	}
}
</script>
