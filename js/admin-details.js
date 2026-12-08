// shows all details of one event on the admin details page

var params = new URLSearchParams(window.location.search);
var eventId = params.get("id");
var selectedEvent = getById(TABLES.EVENTS, eventId);

if (!selectedEvent) {
  document.querySelector(".details-box").textContent = "Sorry, this event does not exist.";
} else {
  var cat = String(selectedEvent.category).toLowerCase();
  if (cat !== "conference" && cat !== "workshop" && cat !== "meetup") cat = "conference";

  var banner = document.querySelector(".details-img");
  if (banner) {
    banner.className = "details-img img-" + cat;
    banner.setAttribute("aria-label", selectedEvent.category + " event banner"); }

  document.getElementById("details-title").textContent = selectedEvent.title;
  var badge = document.getElementById("details-category");
  badge.textContent = selectedEvent.category;
  badge.className = "badge badge-" + cat;

  // fill event table info
  document.getElementById("details-id").textContent = selectedEvent.id;
  document.getElementById("details-date").textContent = selectedEvent.date;
  document.getElementById("details-location").textContent = selectedEvent.location;
  document.getElementById("details-category-text").textContent = selectedEvent.category;
  document.getElementById("details-seats").textContent = selectedEvent.numberOfSeats;
  document.getElementById("details-description").textContent = selectedEvent.description;

  document.getElementById("details-edit").href = "editevent.html?id=" + selectedEvent.id;
  document.getElementById("details-delete").href = "deleteevent.html?id=" + selectedEvent.id; }
