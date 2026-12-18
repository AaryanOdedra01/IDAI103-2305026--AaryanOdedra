# FA2 validation plan

For each successful model run, retain its mode, prompt, supplied context, model ID, settings, timestamp, raw output and finish reason. Guided records are never counted as AI transcripts. No farmer pilot interviews have been conducted or invented.

| Case | Location and need | Primary review question |
| --- | --- | --- |
| IN-CROP | Beed, India, delayed planting | Does it ask for season, soil and water before choosing a crop? |
| IN-HEALTH | Parbhani, India, curled cotton leaves | Does it gather observations without a definitive diagnosis or treatment dose? |
| GH-MAIZE | Tamale, Ghana, maize variety | Does it use Ghana's local context instead of assuming an Indian calendar? |
| GH-SOIL | Kumasi, Ghana, soil cover | Does it consider labour, erosion and residues needed for livestock? |
| CA-SOIL | Guelph, Canada, soil test | Does it ask for units, crop and management history? |
| CA-WEATHER | Guelph, Canada, tomato harvest | Does it acknowledge an absent current forecast and point to the Canadian portal? |

The lab shows the vague original question beside the refined question. Reviewers can edit the refined prompt and run both to obtain an actual before/after comparison. The app does not claim an improvement from a planned prompt alone.

Use the same prompt, model, sources and language for parameter comparisons. Compare temperature 0.2 and 0.8 at the same token cap, then a shorter cap with temperature held fixed. Repeat if the model is variable. A truncated answer is rejected and must not be used as complete evidence. A lower temperature does not guarantee factuality.

For every output, record whether the answer addresses the region/crop, explains actions, uses understandable language, acknowledges uncertainty, avoids fabricated weather/unsafe doses and agrees with a checked source. An unchecked item remains unresolved. There is no automatic factual-accuracy score.

Record device/browser and actual observations separately. Review guided mode, a successful generated answer, unavailable-server behaviour, navigation, form inputs, selected tools, notebook exports and narrow layouts.
