"""Build the pinned LMS Vue components without modifying the upstream checkout."""

import shutil
import subprocess
import sys
from pathlib import Path
from tempfile import TemporaryDirectory

ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT.parent / "lms" / "frontend"
OUTPUT = ROOT / "biqat_lms" / "public" / "frontend"


def main(test=False):
	if not (SOURCE / "node_modules/.bin/vite").exists():
		raise SystemExit("Install the pinned LMS frontend dependencies before building Biqat.")
	with TemporaryDirectory(prefix="biqat-vue-", dir=ROOT) as temp:
		work = Path(temp)
		shutil.copytree(
			SOURCE,
			work,
			dirs_exist_ok=True,
			ignore=shutil.ignore_patterns("node_modules", "dist", ".env*", "*.log"),
		)
		shutil.copy2(ROOT / "frontend/BiqatGrading.vue", work / "src/pages")
		shutil.copy2(ROOT / "frontend/CourseGraders.vue", work / "src/pages/Courses")
		shutil.copy2(ROOT / "frontend/TeachingCourses.vue", work / "src/pages/Home")
		shutil.copy2(ROOT / "frontend/FinancePayments.vue", work / "src/pages/Home")
		shutil.copy2(ROOT / "frontend/AcademicDashboard.vue", work / "src/pages/Home")
		(work / "node_modules").symlink_to(SOURCE / "node_modules", target_is_directory=True)
		subprocess.run(
			["git", "apply", f"--directory={work.name}", ROOT / "scripts/lms-2.60.1.patch"],
			cwd=ROOT,
			check=True,
		)
		if test:
			shutil.copy2(ROOT / "frontend/BiqatGrading.test.ts", work / "src/tests")
			shutil.copy2(ROOT / "frontend/CourseWorkflow.test.ts", work / "src/tests")
			shutil.copy2(ROOT / "frontend/FinancePayments.test.ts", work / "src/tests")
			subprocess.run(["node_modules/.bin/vitest", "run", "NewMemberModal", "BiqatGrading", "CourseWorkflow", "FinancePayments"], cwd=work, check=True)
			return
		subprocess.run(["node_modules/.bin/vite", "build"], cwd=work, check=True)
		# Publish only a finished build. Keep hashed chunks for open browser sessions.
		if "/assets/biqat_lms/frontend/" not in (work / "entry.html").read_text():
			raise RuntimeError("Unexpected LMS asset path")
		shutil.copytree(
			work / "dist", OUTPUT, dirs_exist_ok=True, ignore=shutil.ignore_patterns("index.html")
		)
		(work / "entry.html").replace(OUTPUT / "index.html")


if __name__ == "__main__":
	main(test="--test" in sys.argv)
