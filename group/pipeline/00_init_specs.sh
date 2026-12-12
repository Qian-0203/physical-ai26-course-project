#!/usr/bin/env bash
# Copy the shipped spec templates of the chosen task into my_specs/ (never overwrites).
# Usage: group/pipeline/00_init_specs.sh [axis ...]
#   axes: object_pose image_augmentation object_property (default: all three)
# Filling in the "TODO" values is the group's design decision; see docs/<axis>.md.
source "$(dirname "$0")/common.sh"

axes=("$@")
[ "${#axes[@]}" -eq 0 ] && axes=(object_pose image_augmentation object_property)
mkdir -p my_specs
for axis in "${axes[@]}"; do
    src="specs/${TASK}/${axis}.ttl"
    dst="my_specs/${axis}.ttl"
    if [ -e "${dst}" ]; then
        echo "keep existing ${dst}"
    else
        cp "${src}" "${dst}" && echo "copied ${src} -> ${dst}"
    fi
done
echo "Next: replace every \"TODO\" in my_specs/*.ttl (grep -n TODO my_specs/*.ttl)."
