# Protect an artistic revision

For a drawn face, [direct comparison with the source portrait and expressions](2d-face-reference.md) is mandatory. Preserve the source separately from the strongest in-game baseline.

Use for an approved character, object or location under revision. Keep the existing [visual contract](visual-contract.md), [controlled captures](visual-quality.md), gameplay, motion and delivery requirements. The [StudioIgor study](third-party-notices.md) informed the choice of comparisons. The tools here operate locally. The examples are diagnostic, with no new approval authority.

## Choose what the player must still recognise

Keep a short record in the current asset notes. Name the strongest accepted revision for each protected quality. Record the requested change, allowed differences, subject size, view, state, and why a player would notice a loss. Save original sources and dependencies before editing. Never silently promote a repair to the reference. A concept governs the intended identity. Use an accepted in-engine image for regression checks under repeatable rendering.

| Identity cue | What to measure | When to challenge it |
| --- | --- | --- |
| Silhouette and proportions | Head and body extents, contour breaks, negative space, visible face spacing | Turn, reach, extreme bend, minimum gameplay size |
| Asymmetry | Anatomical side of a crest, one earring, weapon grip, distinctive patch | Opposite side, mirroring, occlusion and reappearance |
| Bearing and gesture | Gaze relative to chest, wrist relative to shoulder, contact and release, characteristic pause | Entry, apex and recovery on the original clock |
| Costume and surface | Sleeve to hand, cuff to boot, locks over collar, pattern direction and spacing | Silhouette against bright and dark scenery, grazing light, motion |

Choose specific visible relationships. A hidden eye has no valid visible landmark until it reappears. Check absence and reappearance separately. For a revision to timing use matched poses to assess identity, then inspect the original playback times separately. A stable frontal portrait can coexist with an unusable turn. See [character art](character-art.md), [contacts](character-contacts.md) and [motion](motion-quality.md).

## Try to break the result

- Capture a normal approach, first turn, oblique view, nearest legal view and abrupt detail transitions. Step through a demanding animation. Compare the same phase, heading, actor, renderer, environment, exposure, camera, viewport, and seed across revisions. Keep both original files. Record changes in one variable per diagnostic pass.
- [review_views.gd](../scripts/review_views.gd) returns world coordinates for a low, level and elevated ring around a centre, then one closer position. For example, call `preload("res://review_views.gd").orbit(target, 7.1, 12)` in a copy of a test scene. Aim at the subject. Inspect distance to the floor and clipping planes first. Adjust the centre or radius to preserve framing. Record any inaccessible stations and their replacements. Use a fixed legal route for gameplay evidence as well. Sampling selected views does not cover every pose between samples.
- Under a broad source check value groups and colour. Under a moving highlight check response, highlight width, clipping and apparent roughness. Under a raking light inspect seams, relief and directional grain. Measure motif spacing against a known length. Repeat on both sides of a UV seam and at a distance where mipmaps change. Use a neutral material and the original geometry to isolate lighting faults. Check reflections while moving under the actual game renderer. A brighter region alone cannot identify a changed material.
- On failure, preserve the actual frame and neighbouring frames. Reproduce the defect under the same conditions. Fix its cause, replay the failed passage, then check all protected areas including the strongest earlier view. Test reimported assets with [delivery checks](3d/delivery.md). Keep the failure in the record. Revert affected sources into a fresh work area first and account for dependencies.

Reopen a clean unpack and replay the same captures. Check Godot import metadata, texture compression, mipmaps and generated files whenever poses match but pixels change. An atlas extracted from an embedded GLB can be mistaken for an independently authored texture if packaged without its generator metadata. Verify which file owns the artwork. Either let the importer recreate a confirmed derivative from its authoritative source or retain its required import settings. Never discard unique or edited texture data.

## Compare a reference by eye

Open [anchors.html](../scripts/anchors.html) with its sibling anchor_math.js in a modern browser with Web Crypto. Load two local images. Check projection, horizon, pose and aspect before placing any points. Use the grid or grayscale as needed. Enter a distinct name, click each image and add the pair. In overlay mode the line runs from amber reference to mint result. Adjust transparency or switch A/B using the button. Hide annotations for the final inspection. All layers keep the original framing.

Save JSON before replacing a frame. The record binds both image hashes and dimensions. Reload against that same pair. Replacing only the render keeps reference coordinates for remeasurement. Use the remeasure button on each outstanding row and click the new result. Replacing the reference clears the set. Pixel offsets use the result dimensions, positive right and down. Registration and manual clicks are estimates. For silhouettes and masked landmarks see [3D tools](3d/tools.md).

## Run a repeatable comparison

[art_review.py](../scripts/art_review.py) requires Python 3.10+, Pillow and NumPy. Use trusted local folders, immutable inputs during the run, and fresh output paths with existing parents. Prepare opaque RGB or RGBA PNGs in the same sRGB display space, with identical dimensions. Convert and composite explicitly outside the helper and retain originals. For each capture give a unique ID, relative PNG path, tick, width and height, and stable identifiers for actual view, pose and light settings. Include associated renderer and state settings in the view identifier or a referenced immutable record. Compare recorded metadata from each run. The helper cannot verify that labels describe the pixels.

```python
from pathlib import Path
from art_review import freeze, review, restore

# In practice collect all stations and phases before freezing.
case = dict(id="beak-side", file="side.png", tick=60, size=[1280,720],
            view="godot-mobile-quarter-v2", pose="greeting-apex", light="overcast-v1")
areas = {"beak-side": [
    dict(name="crest", box=[405,42,132,115], metric="rgb", limit=2.0),
    dict(name="inlay", box=[760,432,140,70], metric="grain", limit=0.5)]}
vault = Path("accepted-copy")
key = freeze(Path("accepted"), [case], areas, ["actor.gd"], vault)
# Save key in the existing independent evidence record. Supply that value on later runs.
result = review(vault, key, Path("revision"), [case], Path("inspection"), keep=4)
print(result["findings"])
# When needed, recover just this source into a new path.
restore(vault, key, "actor.gd", Path("recovered.gd"))
```

- Set regions and positive tolerances before looking at the candidate. Use repeated good captures to estimate ordinary variation. Include a known failure and an unchanged control. Preserve every required view. One large area can conceal a missing fingertip. Boxes are integer x, y, width, height from top left. Each dimension is at least two pixels. Paths use forward slashes within the input directory.
- `rgb` measures mean absolute channel change on a 0–255 scale. The other metrics use display luma with weights 0.2126, 0.7152 and 0.0722. `bright` is absolute change in percentage points at or above 240. `contrast` measures change in standard deviation. `grain` measures change in the mean of horizontal and vertical absolute neighbour differences. Both are in code values. Neither is a direct roughness or texture-scale measurement.
- Each region is ranked by its chosen change divided by its own tolerance. The largest ratio governs the frame. Values above one enter findings. report.json retains every measurement, and the first keep pairs are copied at native resolution. A missing, mismatched or unreadable frame blocks comparison. The returned key protects the frozen index only if stored separately. Recovery checks the named file against that index and refuses to overwrite a destination.
- Inspect the top results at 1× and at gameplay scale. Compare intentional changes with protected regions independently. A clean control validates the setup for those samples only. This is neither automatic art approval nor a replacement for checking a moving image.

## When the object disappears behind scenery

Use a paired diagnostic draw when small surface differences may be diluted by unrelated pixels. Keep the same camera, time, object shape, depth testing, lighting, seed and render settings. Substitute only the relevant material with a strongly contrasting unlit colour. Avoid glow, cast-light changes, transparent geometry, moving reflections and other effects that change unrelated pixels. Inspect the resulting mask in the original context.

Call `visibility(original, tagged, box, minimum_pct, floor=24, candidate=revision, limit=rgb_limit)` with matching H×W×3 uint8 RGB arrays. The method selects pixels where a channel in the tagged draw differs from the original by at least floor code values. Set a minimum useful percentage of **the box** from the required visible detail before inspection. Below it, record unverified and find another view. Otherwise compare RGB on those pixels, keeping the full-frame and original regional comparisons for displaced features and silhouette changes. A missing feature in the candidate must not remove its own test pixels. Keep the mask tied to the original. The estimate is affected by antialiasing, occlusion and similarity to the diagnostic colour. An unverified observation cannot close the affected check.
