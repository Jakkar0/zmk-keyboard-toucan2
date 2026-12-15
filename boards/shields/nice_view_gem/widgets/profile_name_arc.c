#include <string.h>

#include "profile_name_arc.h"
#include "../assets/custom_fonts.h"

#define NAME_LEN 8

static const char *profile_name(int index) {
    static char name[NAME_LEN + 1];
    const char *slot = CONFIG_TOUCAN_BLE_PROFILE_NAMES;

    for (int i = 0; i < index; i++) {
        slot = strchr(slot, ',');
        if (slot == NULL) {
            return NULL;
        }
        slot++;
    }

    size_t len = strcspn(slot, ",");
    if (len == 0) {
        return NULL;
    }
    if (len > NAME_LEN) {
        len = NAME_LEN;
    }

    memcpy(name, slot, len);
    name[len] = '\0';
    return name;
}

void draw_profile_name(lv_obj_t *canvas, const struct status_state *state) {
    const char *name = profile_name(state->active_profile_index);
    if (name == NULL) {
        return;
    }

    lv_draw_label_dsc_t label_dsc;
    init_label_dsc(&label_dsc, LVGL_FOREGROUND, &quinquefive_8, LV_TEXT_ALIGN_RIGHT);
    /* box stops short of the profile dots at x 126 */
    lv_canvas_draw_text(canvas, 2, 143, 118, &label_dsc, name);
}
