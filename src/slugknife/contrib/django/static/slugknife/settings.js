/* slugknife: hands the slug language from the Django setting to admin/js/urlify.js.
 * Loaded by slugknife's admin/prepopulated_fields_js.html; an empty value means base table only.
 */
(function () {
    'use strict';
    var script = document.getElementById('slugknife-settings');
    if (script) {
        window.SLUGKNIFE_LANGUAGE = script.dataset.language || null;
    }
}());
