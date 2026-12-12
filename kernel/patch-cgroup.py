#!/usr/bin/env python3
from pathlib import Path
import re

mem = Path("mm/memcontrol.c")
hdr = Path("include/linux/memcontrol.h")
cpu = Path("kernel/cgroup/cpuset.c")

m = mem.read_text()
h = hdr.read_text()
c = cpu.read_text()

# Remove only the local duplicate, and only when its body is the
# expected root_mem_cgroup comparison and the header has the same one.
mem_fn = re.compile(
    r"(?m)^static\s+inline\s+bool\s+mem_cgroup_is_root"
    r"\s*\(\s*struct\s+mem_cgroup\s*\*\s*memcg\s*\)"
    r"\s*\{\s*return\s*\(\s*memcg\s*==\s*root_mem_cgroup\s*\)"
    r"\s*;\s*\}\s*\n"
)
if len(mem_fn.findall(m)) != 1 or len(mem_fn.findall(h)) != 1:
    raise SystemExit("Несподіване визначення mem_cgroup_is_root; патч не застосовано.")

# Keep the helper and its argument type under the same config guard.
struct_guard = re.compile(
    r"#ifdef\s+CONFIG_CPUSET_ASSIST\s*\n"
    r"struct\s+cs_target\s*\{[^}]*\}\s*;\s*\n#endif",
    re.S,
)
helper = re.compile(
    r"(?ms)^static\s+ssize_t\s+cpuset_write_resmask_assist\s*"
    r"\([^)]*struct\s+cs_target\s+tgt[^)]*\)"
    r"\s*\{.*?^\}"
)
matches = list(helper.finditer(c))
if not struct_guard.search(c) or len(matches) != 1:
    raise SystemExit("Несподівана структура cpuset.c; патч не застосовано.")

start, end = matches[0].span()
if c[:start].rstrip().endswith("#ifdef CONFIG_CPUSET_ASSIST"):
    raise SystemExit("Функція вже під умовою; перевірте джерело вручну.")

new_m = mem_fn.sub("", m, count=1)
new_c = (
    c[:start]
    + "#ifdef CONFIG_CPUSET_ASSIST\n"
    + c[start:end]
    + "\n#endif /* CONFIG_CPUSET_ASSIST */"
    + c[end:]
)

mem.write_text(new_m)
cpu.write_text(new_c)
print("Патчі memcontrol.c та cpuset.c застосовано.")
