# Shape construction and local sculpt

Start with a single whole-object silhouette, a flat neutral material view, an alternate projection and one close view of the risky junction. Place the intended scale proxy in the scene. Hide support geometry for visual comparisons. Respect deliberate geometric or toy-like art.

## Diagnose the source of the artifact

| Symptom | Check | Intervention |
| --- | --- | --- |
| Round lighting on a polygonal outline | Silhouette with normals hidden | Add rings along the bend or sides around the profile exactly where the outline breaks. |
| Striped highlight on a good outline | Face orientation, custom normals, smoothing and scale | Fix the shading discontinuity before changing volume. |
| Soft but generic tube | Width, depth, centerline and where the widest station occurs | Move the mass off center, flatten a section, shape the ends and test side depth. |
| Two joined balls still read as pieces | Look for a valley or pinched contact shadow | Bridge matching loops and shape the transition. For separate pieces build a rim or seat. |
| Puffy manufactured object | Check highlight width relative to flat planes at play distance | Limit bevels to selected edges. Keep an intentional highlight break. |
| Busy detail and weak identity | Hide surface marks and small children | Redistribute primary masses and negative space. Restore only useful detail. |

## A practical section brush

Inside an authoring script add the installed scripts directory to the module search path. Build in a new collection. This example forms a curved, narrowing crest in local coordinates.

```python
import bpy
from form_sections import mesh_object
crest = mesh_object(
    "Crest", bpy.context.collection,
    [(0,0,0), (.04,0,.22), (.13,.03,.43), (.19,.09,.55), (.22,.12,.60)],
    [(.06,.035), (.11,.04), (.085,.028), (.04,.018), (.006,.004)],
    sides=12, axis=(1,0,0), rolls=[0,.08,.18,.25,.28])
```

Each point has two positive semi-axes in scene units. Keep centers ordered from root to tip. The tool carries the section orientation along the bend. Rolls are absolute radians relative to that frame. Choose an initial axis away from the first tangent. Keep the last ring small and nonzero. A fold that turns directly back needs another path or a wider bend. Inspect inside curves for self-intersection. End caps share UV space with the sides. Repack before unique painting.

Use sparse controls first. Change shape with the relative location of the shoulder, belly and tip. At a soft junction add a transitional section either side of the bend. Use a live subdivision modifier to round the outline, then recheck volume, cap shrinkage, cost and the exported mesh. For angular art keep flat intentional breaks. A bevel's visible radius depends on scale. Respect constraints and animation before applying transforms.

## Construction recipes

- **Bent limb**. Lay a joint line and an inside compression arc. Place the widest forearm near the elbow, reduce wrist depth and test the grip in profile. Only apply anatomical landmarks supported by the chosen design.
- **Ribbon**. Sketch two edges around a returning loop. Keep a visible interior space. Narrow the band at the knot, widen it around the turn, give it a thin edge and orient folds with tension. Compare the specular band from an oblique angle.
- **Hair lock or leaf**. Start with a root plane, redirect the tip and rotate the thin axis. Separate supporting locks from accents. Test roots, overlaps and grouped shadows before duplicating.
- **Soft joint**. For skin with a continuous surface, match tangent and section width on each side. For a boot cuff or collar, preserve the seam, contact shadow and thickness. Test both in the extreme pose.

## Sculpt without losing control

For a new disposable blockout change the largest planes at low resolution. Inspect its shadow and profile after broad grab, flatten or clay operations. Remesh only a disposable copy if topology prevents a planned change. Test voxel size on the smallest intentional opening. For an established face or rig, preserve vertex count and order with masks, lattice, shape keys or compatible multiresolution edits. Check the far side of a thin part after each deep operation. Hide the groom while shaping skin. Rebind affected roots and test poses after topology changes. See [recovery](recovery.md).

Keep before and after views under identical conditions and decide whether the actual symptom improved. Use the smallest evidence set that also protects adjacent zones.
