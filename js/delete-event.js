// handles deleting an event and all registrations linked to it

 // get the event id from the url
var params = new URLSearchParams(window.location.search);
var eventId = params.get("id");

// get the selected event
var selectedEvent = getById(TABLES.EVENTS, eventId);

// get the elements from the html page
var eventTitle = document.getElementById("delete-event-title");
var eventIdText = document.getElementById("delete-event-id");
var eventDate = document.getElementById("delete-event-date");
var eventLocation = document.getElementById("delete-event-location");

var confirmButton = document.getElementById("confirm-delete");
var messageBox = document.getElementById("delete-msg");

// show messages to the user
function showMessage(message, type) {
    messageBox.textContent = message;
    messageBox.className = "form-msg " + type; }
// check if the event exists
if(!selectedEvent){

    showMessage("Event not found.", "error");
    confirmButton.disabled = true;

} else {

    // display the event information
    eventIdText.textContent = selectedEvent.id;
      eventTitle.textContent = selectedEvent.title;
    eventDate.textContent = selectedEvent.date;
     eventLocation.textContent = selectedEvent.location; }

// delete the event after confirmation
confirmButton.addEventListener("click", function() {


    if(!selectedEvent) {
        showMessage("Event not found.", "error");
        return; }

    // ask the admin to confirm deletion
    var confirmDelete = confirm(
        "Are you sure you want to delete this event? All registrations for this event will also be deleted."
);

   if (!confirmDelete) {
        return; }


    // delete all registrations related to this event
    removeWhere(TABLES.REGISTRATIONS, function(registration) {
        return String(registration.eventId) === String(eventId); });

    // delete the event
    var result = remove(TABLES.EVENTS,eventId);



    if (result) {


        showMessage("Event deleted successfully!", "success");


        setTimeout(function() {
            window.location.href = "adminevents.html";
        }, 1000);

    } else {
        showMessage("Something went wrong. Please try again.", "error"); } });
