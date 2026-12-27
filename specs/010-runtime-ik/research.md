# Technical choices

The installed 1.4.0 guide distinguishes IK from baked clips, support and motion ownership. Its sampler inspects local tracks in isolation. That cannot establish the final post-IK pose.

- [TwoBoneIK3D](https://docs.godotengine.org/en/4.7/classes/class_twoboneik3d.html) takes a bend guide and targets. Use a directed pole away from the chain axis. Treat terminal orientation separately.
- [SkeletonModifier3D](https://docs.godotengine.org/en/4.7/classes/class_skeletonmodifier3d.html) runs on the result of the mixer. [Skeleton3D](https://docs.godotengine.org/en/4.7/classes/class_skeleton3d.html) provides skeleton_updated for the resulting pose. Manual advance queues a deferred update in the [4.7 implementation](https://github.com/godotengine/godot/blob/4.7-stable/scene/3d/skeleton_3d.cpp). Measure in the signal, before restoration.
- A [physics ray query](https://docs.godotengine.org/en/4.7/classes/class_physicsdirectspacestate3d.html) supplies actual hit, normal and collider. Cache stance in the support's local space. Limit to trusted demonstration scenes.
- The active skill already covers local sampling, drift, transfers and rig sanity. Extend the missing runtime stage without changing these contracts.
