# Visual assets

The built-in ImageGen tool generated a hero photograph, an image containing six editorial scenes and two individual service photographs. The original logo was then placed in each scene as a separate raster element, and the finished assets were exported as optimised WebP images. The supplied original logo file was preserved.

- `app/static/images/hero/van-wrap-*.{avif,webp}` (current homepage hero)
- `app/static/images/hero/moving-*.{avif,webp}` (original hero versions)
- `app/static/images/gallery/{packing,household,office,loading,transport,delivery,furniture,vehicle}.webp`
- `app/static/images/logos/smartshift-original.png`
- `app/static/images/common/smartshift-promotion.webp`

## ImageGen prompts

**Homepage vehicle wrap**

The built-in ImageGen tool edited the original hero using the About page vehicle and the original company logo as references. The homepage uses optimised AVIF sizes with WebP fallbacks.

> Use case: identity-preserve image edit for the SmartShift homepage hero. Image 1 is the edit target, a wide 3:2 photo with a dark left side for site text, evening sky, modern home, driveway, boxes and a blue truck. Image 2 is the supplied About page vehicle reference. Image 3 is the official company artwork to use as the lettering and mark reference.
>
> Replace ONLY the vehicle in Image 1 with the SmartShift vehicle appearance from the MID-LOWER part of Image 2. Keep the dusk setting, orange headlights and pavement reflections, existing framing and photography direction, both movers, boxes, house, foliage and dark open left third. Keep the vehicle facing left with roughly the same position and scale so it will fully fit on responsive website crops. Use a realistic white cab-over moving van with a light silver-white cargo box, deep cobalt corner panels with smooth curves, a sweeping bright orange wave along the lower body, and a matching narrow orange and blue accent on the cab. Integrate the exact original blue/orange Smartshift Packers and Movers wordmark and roof/truck symbols into the large light area of the wrap. Follow the panel perspective, seams, natural tint, texture and warm dusk reflections. The logo should be sized like Image 2 and feel naturally printed directly on the van. Keep the white field continuous across the whole cargo box; remove the pasted square logo card, its margins, and every sharp rectangular label edge. Reproduce company name accurately: “Smartshift” and “Packers and Movers”; keep typography and proportions from the logo reference. No headline or captions in the scene, no extra brand marks, no plate text, no watermark. Render a wide horizontal 3:2 photo with the scene and dark copy area in Image 1 and the vehicle livery in Image 2.

**Hero**

> Use case: photorealistic-natural. Asset type: full-bleed hero photo for a premium Vellore relocation website. Wide horizontal 3:2 editorial photograph, photographic realism, low camera perspective with strong cinematic composition. Modern contemporary South Indian home with sandstone and warm timber, amber interior lights, mature lush vegetation; dark blue dusk with a copper-violet sunset. Large clean modern box moving truck in cool navy blue with a single sophisticated bold orange diagonal on the truck cargo box (no branding or text), side and front visible, nose points LEFT, truck is at center-right, fully visible. Truck size around 55% of entire image width. Two professional Indian movers in plain navy shirts carry kraft boxes by the open home entry, with small stack of packing boxes in the bottom right foreground. Subtle orange-reflected painted road marking on the asphalt and natural cinematic headlights. Left third of image should be dark, with atmospheric foliage and very little detail for blending into a navy background. Rich deep blue shadows and realistic warm amber reflections. Premium real-world commercial photography, no letters, no logos, no watermark, no graphic borders.

**Gallery**

> Use case: photorealistic-natural. Asset type: moving website gallery photography contact sheet. A clean 3-column by 2-row contact sheet of SIX different cinematic commercial photography frames about moving home in contemporary South India, perfectly equal cells, sharp edge-to-edge divisions and NO padding, gutters, grid line, text, logo, border, or watermark. Landscape 3:2 overall dimensions. Treat every image as a full independently framed shot. Top left: closeup kraft cartons, packing tape and tissue on warm oak. Top middle: navy-shirted Indian mover carrying a cardboard box in a bright contemporary living room. Top right: modern Indian workplace with stacked cardboard boxes and packed office chairs, floor to ceiling windows. Bottom left: two Indian movers loading boxes up the ramp at the back of a navy cargo truck. Bottom middle: navy box truck driving along a tree-lined South Indian road in late afternoon. Bottom right: warm modern sunlit new home with cardboard boxes beside a sofa. Consistent visual art direction, rich navy, earth, and amber tones, premium editorial photography with credible human details, unbranded.

**Furniture handling**

> Use case: photorealistic-natural. Asset type: landscape service hero photograph for furniture moving. An Indian mover in a plain navy shirt carefully guides a padded, partly wrapped armchair through a spacious modern South Indian home doorway, with a second mover supporting the opposite side. Feature the wrapped chair as the clear main subject. Natural late afternoon light, premium editorial logistics photography, oak, kraft brown and deep blue tones. Frame the subject centrally with ample background. No text, logos or watermark. The authentic SmartShift logo will be applied to the image separately.

**Vehicle transportation**

> Use case: photorealistic-natural. Asset type: landscape service hero photograph for vehicle transportation enquiries. A contemporary silver compact car, viewed from a rear three-quarter angle, sits securely on a stationary professional navy vehicle transporter in a tidy outdoor logistics yard in South India. Premium editorial photograph, balanced centered composition, cinematic but realistic low evening lighting, subtle amber highlights, navy and neutral colours. No text, logos or watermark. The authentic SmartShift logo will be applied to the image separately.


## Expanded service and gallery imagery

The built-in ImageGen tool produced six new moving scenes for the expanded catalogue. Each tile was saved as WebP with the unchanged SmartShift logo composited in the upper-right corner. The tiles are illustrations and are not used as photos of the reported completed move.

- `app/static/images/gallery/{appliances,commercial,industrial,bike,parcel,part-load}.webp`

> Use case: photorealistic-natural. Asset: branded SmartShift Packers and Movers website photography contact sheet, with the original company logo to be composited locally after generation. Create a landscape image arranged as an exact 3-column, 2-row grid with six equal square images, no gutters, text, watermarks or borders. Each square is an independent full-frame photograph. Top left: two Indian movers protectively wrapping a freestanding washing machine with moving blanket and stretch wrap in a bright home. Top middle: packed cartons and a folded retail display in a modern Indian shop being relocated. Top right: clean factory equipment and a mover with PPE preparing a non-operating machine for relocation on a pallet in an airy warehouse. Bottom left: a roadworthy scooter and motorcycle secured onto a stationary transport trailer in a depot, focus on the scooter. Bottom middle: assorted modest courier cartons neatly stacked on a dispatch counter with packing tape. Bottom right: a stationary partially loaded moving truck with several separate compact stacks of boxes and a pair of chairs, empty space clearly visible inside the truck. Premium cinematic logistics editorial photography in contemporary South India, earthy kraft colours, navy shirts, soft warm lighting. All framing should leave a little negative space in the upper-right of each cell for a small company logo plaque. Realistic objects, no written text, no generated logos.
