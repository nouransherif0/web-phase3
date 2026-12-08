// loads all events in the admin table with view, edit, and delete links

//get the table body from the html page
var eventsTable = document.getElementById("events-table-body");

//get all events from localstorage
var events = getAll(TABLES.EVENTS);
// remove old rows before displaying the events
eventsTable.textContent = "";

function makeCell(text){
    var cell = document.createElement("td");
    cell.textContent = text;
      return cell; }

function makeActionLink(href, className, label){
    var link = document.createElement("a");
    link.href=href;
    link.className = className;
   link.textContent = label;
    return link; }

// check if there are no events
if(events.length === 0) {

    var row = document.createElement("tr");
    var cell = document.createElement("td");

    cell.colSpan=7;
    cell.textContent = "No events found.";

    row.appendChild(cell);
    eventsTable.appendChild(row); }
// display all events in the table
else {

    events.forEach(function(event) {

        var row = document.createElement("tr");

        row.appendChild(makeCell(event.id));
        row.appendChild(makeCell(event.title));
        row.appendChild(makeCell(event.date));
        row.appendChild(makeCell(event.location));
        row.appendChild(makeCell(event.category));
          row.appendChild(makeCell(event.numberOfSeats));
        var actionsCell = document.createElement("td");
         var encodedId = encodeURIComponent(event.id);
        actionsCell.appendChild(makeActionLink("admindetails.html?id=" + encodedId, "btn btn-small", "View"));
        actionsCell.appendChild(document.createTextNode(" "));
        actionsCell.appendChild(makeActionLink("editevent.html?id=" + encodedId, "btn btn-small", "Edit"));
        actionsCell.appendChild(document.createTextNode(" "));
        actionsCell.appendChild(makeActionLink("deleteevent.html?id=" + encodedId, "btn btn-small btn-danger", "Delete"));
        row.appendChild(actionsCell);

        eventsTable.appendChild(row); }); }
