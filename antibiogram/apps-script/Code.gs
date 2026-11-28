/**
 * SCH Antibiogram web app.
 * Deploy > New deployment > Web app: Execute as "Me", Who has access "Anyone".
 */
function doGet() {
  return HtmlService.createTemplateFromFile('Index')
    .evaluate()
    .setTitle('SCH Antibiogram')
    .addMetaTag('viewport', 'width=device-width, initial-scale=1')
    .setXFrameOptionsMode(HtmlService.XFrameOptionsMode.ALLOWALL);
}

/** Pastes another project file (the datasets) into Index.html. */
function include(name) {
  return HtmlService.createHtmlOutputFromFile(name).getContent();
}
