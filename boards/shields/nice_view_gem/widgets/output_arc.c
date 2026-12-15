#include <string.h>

#include <zephyr/kernel.h>
#include "output_arc.h"
#include "../assets/custom_fonts.h"

/* One letter per line, reading downwards, last letter on the bottom row. */
static void draw_label(lv_obj_t *canvas, const char *label) {
    lv_draw_label_dsc_t label_dsc;
    init_label_dsc(&label_dsc, LVGL_FOREGROUND, &quinquefive_8, LV_TEXT_ALIGN_LEFT);

    lv_coord_t step = lv_font_get_line_height(&quinquefive_8);
    lv_coord_t y = 143 - (strlen(label) - 1) * step;

    for (const char *c = label; *c != '\0'; c++, y += step) {
        char glyph[] = {*c, '\0'};
        lv_canvas_draw_text(canvas, 12, y, SCREEN_WIDTH, &label_dsc, glyph);
    }
}

void draw_output_status(lv_obj_t *canvas, const struct status_state *state) {
    switch (state->selected_endpoint.transport) {
        case ZMK_TRANSPORT_USB:
            draw_label(canvas, "USB");
            break;
        case ZMK_TRANSPORT_BLE:
            draw_label(canvas, "BLE");
            break;
        default:
            draw_label(canvas, "NULL");
            break;
    }
}
