// storage.js - handles all localstorage reading and writing
var STORAGE_PREFIX = 'eventhub_';
var TABLES = { USERS: 'users', EVENTS: 'events', REGISTRATIONS: 'registrations' };
function tableKey(table) {
  return STORAGE_PREFIX + 'table_' + table; }


function counterKey(table){
  return STORAGE_PREFIX + 'next_id_' + table; }

function readTable(table){
  try {
     var raw = localStorage.getItem(tableKey(table));

    if(raw === null) return [];
    var data = JSON.parse(raw);
    if (Array.isArray(data)) {
      return data; }
     return [];
  } catch (err){
    return []; } }

function writeTable(table, rows) {
  try {
    localStorage.setItem(tableKey(table),JSON.stringify(rows));
      return true;
   } catch (err){
    return false; } }
// get next id from counter so deleted ids are never reused
function getNextId(table, rows) {
  var maxId = 0;
  for (var i = 0; i < rows.length; i++){
     var num=Number(rows[i].id);
    if (num > maxId) maxId = num; }


  var next = 0;
    try {
     next = parseInt(localStorage.getItem(counterKey(table)), 10);
    } catch (err) {
    next=0; }
  if (isNaN(next) || next <= maxId) {
    next=maxId + 1; }

  try {
    localStorage.setItem(counterKey(table),String(next+1));
  } catch (err) {
    // ignore storage error
   }
  return next; }

function getAll(table){
  return readTable(table); }

function getById(table,id) {
  var targetId = Number(id);
  var rows=readTable(table);

  for (var i=0; i < rows.length; i++){
    if(Number(rows[i].id) === targetId) {
      return rows[i]; } }
  return null; }
function insert(table, record){
 var rows = readTable(table);
  var newItem={};
  for(var key in record) {
    if(record.hasOwnProperty(key)) {
      newItem[key] = record[key]; } }
  newItem.id = getNextId(table,rows);

  rows.push(newItem);
   if(writeTable(table,rows)){
    return newItem; }
  return null; }


function update(table,id,changes){
  var targetId = Number(id);

  var rows = readTable(table);
  for(var i=0; i < rows.length; i++) {
    if (Number(rows[i].id) === targetId) {
      for (var key in changes){
        if (changes.hasOwnProperty(key) && key !== 'id') {
          rows[i][key] = changes[key]; } }
      if(writeTable(table,rows)) {
        return rows[i]; }
      return null; } }
   return null; }

function remove(table, id){
  var targetId = Number(id);
  var rows = readTable(table);
   var left = [];
   for(var i = 0; i < rows.length; i++) {
    if (Number(rows[i].id) !== targetId) {
      left.push(rows[i]); } }
  if (left.length === rows.length) return false;
  return writeTable(table, left); }


function find(table,predicate) {
  var rows=readTable(table);

  var out = [];
  for(var i = 0; i < rows.length; i++) {
    if(predicate(rows[i])){
      out.push(rows[i]); } }
    return out; }

function removeWhere(table,predicate){
    var rows=readTable(table);
  var kept = [];

 for (var i=0; i < rows.length; i++){
     if (!predicate(rows[i])) {
      kept.push(rows[i]); } }
  var count=rows.length - kept.length;
   if(count > 0 && !writeTable(table, kept)) {
    return 0; }
  return count; }
