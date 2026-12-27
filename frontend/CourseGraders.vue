<template>
	<div class="min-w-0 space-y-2">
		<MultiSelect
			v-model="teachers"
			:options="options"
			:label="__('Instructor for grading')"
			:placeholder="__('Select staff by name or email')"
			:disabled="busy || !ready"
			variant="outline"
		/>
		<p class="text-sm text-ink-gray-6">
			{{ __('Grants access to all groups and past submissions. Course editing and public credits stay unchanged.') }}
		</p>
		<p v-if="restricted.length" class="break-words text-sm text-ink-gray-6">
			{{ __('Batch-only access') }} · {{ restricted.join(', ') }}
		</p>
		<p v-if="error" role="alert" class="text-sm text-ink-red-4">{{ error }}</p>
		<Button v-if="changed" variant="solid" :loading="busy" @click="save">
			{{ __('Save grading access') }}
		</Button>
	</div>
</template>

<script setup lang="ts">
import { computed, onMounted, ref } from 'vue'
import { Button, MultiSelect, call, toast } from 'frappe-ui'
import { cleanError } from '@/utils'

const props = defineProps<{ course: string }>()
const options = ref<{ label: string; value: string }[]>([])
const teachers = ref<string[]>([])
const previous = ref<string[]>([])
const restricted = ref<string[]>([])
const busy = ref(false)
const ready = ref(false)
const error = ref('')
const changed = computed(() =>
	teachers.value.length !== previous.value.length ||
	teachers.value.some((name) => !previous.value.includes(name))
)

async function request(save = false) {
	if (busy.value) return
	busy.value = true
	error.value = ''
	try {
		const data = await call(
			save ? 'biqat_lms.teaching.save_course_graders' : 'biqat_lms.teaching.course_graders',
			{
				course: props.course,
				...(save ? { teachers: teachers.value, previous: previous.value } : {}),
			}
		)
		options.value = data.options
		previous.value = [...data.selected]
		teachers.value = [...data.selected]
		restricted.value = data.restricted
		ready.value = true
		if (save) toast.success(__('Grading access saved'))
	} catch (e: any) {
		error.value = cleanError(e.messages?.[0] || e.message || __('Unable to load grading access'))
	} finally {
		busy.value = false
	}
}

function save() {
	return request(true)
}
onMounted(() => request())
</script>
