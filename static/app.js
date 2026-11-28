const fromInput = document.querySelector("#from-date");
const toInput = document.querySelector("#to-date");
const estimate = document.querySelector("#day-estimate");
function updateEstimate() {
  toInput.min = fromInput.value || fromInput.min;
  if (!fromInput.value || !toInput.value) {
    estimate.textContent = "Choose dates to preview leave days.";
    return;
  }
  const start = new Date(fromInput.value + "T00:00:00Z");
  const end = new Date(toInput.value + "T00:00:00Z");
  const length = Math.round((end - start) / 86400000) + 1;
  if (length < 1) {
    estimate.textContent = "To date must be on or after from date.";
    return;
  }
  let days = Math.floor(length / 7) * 6;
  for (let index = 0; index < length % 7; index++) {
    if ((start.getUTCDay() + index) % 7 !== 0) days++;
  }
  estimate.textContent = days + " leave day(s), excluding Sundays.";
}
if (fromInput && toInput) {
  fromInput.addEventListener("change", updateEstimate);
  toInput.addEventListener("change", updateEstimate);
}
