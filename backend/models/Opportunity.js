// Opportunity.js – the PRODUCTS of the Factory Method pattern.
// Opportunity is abstract (it cannot be created directly). Internship, Hackathon and Scholarship
// are the concrete products: each one has its own extra fields and its own validation.

const AppError = require('../utils/AppError');     // to send clear errors (status 400 = bad input)

class Opportunity {                                // abstract product
  constructor(data) {                              // data = the values typed in the form
    if (new.target === Opportunity) {              // "new.target" is the class used with "new": refuse "new Opportunity()"
      throw new Error('Opportunity is abstract: create an Internship, Hackathon or Scholarship');
    }
    this.title = (data.title || '').trim();               // title, without spaces at the start/end ('' if missing)
    this.description = (data.description || '').trim();  // description text
    this.organization = (data.organization || '').trim(); // who offers the opportunity
    this.field = (data.field || '').trim();               // field of study, e.g. Computer Science
    this.location = (data.location || '').trim();         // city or "Online"
    this.deadline = data.deadline;                        // last day to apply, as 'YYYY-MM-DD'
    this.link = (data.link || '').trim();                 // link to the official page
  }

  getType() {                                      // abstract method: every subclass MUST redefine it
    throw new Error('getType() must be implemented by the subclass');
  }

  static isVisibleToStudents(row) {                // isVisibleToStudents(): VALIDATED and the deadline is not passed
    const today = new Date().toLocaleDateString('en-CA'); // today in local time, as 'YYYY-MM-DD'
    return row.status === 'VALIDATED' && String(row.deadline).slice(0, 10) >= today;
  }

  validate() {                                     // checks shared by all types (subclasses add their own)
    if (!this.title) throw new AppError(400, 'Title is required');               // a title is mandatory
    if (!this.organization) throw new AppError(400, 'Organization is required'); // an organization is mandatory
    if (!this.deadline || Number.isNaN(Date.parse(this.deadline))) {             // missing or not a real date
      throw new AppError(400, 'A valid deadline is required');
    }
  }

  toRow() {                                        // turns the object into the columns of the "opportunities" table
    return {
      type: this.getType(),                        // INTERNSHIP, HACKATHON or SCHOLARSHIP (given by the subclass)
      title: this.title,
      description: this.description,
      organization: this.organization,
      field: this.field,
      location: this.location,
      deadline: this.deadline,
      link: this.link,
      duration_months: null,                       // internship-only columns: empty by default
      paid: null,
      event_date: null,                            // hackathon-only columns: empty by default
      max_team_size: null,
      country: null,                               // scholarship-only columns: empty by default
      amount: null,
    };
  }
}

class Internship extends Opportunity {             // concrete product 1
  constructor(data) {
    super(data);                                   // fills the common fields (parent constructor)
    this.durationMonths = data.duration_months ? Number(data.duration_months) : null; // number of months, or empty
    this.paid = data.paid === true || data.paid === 'true' || data.paid === 1 || data.paid === '1'; // the form sends 'true'/'false' as text
  }

  getType() {
    return 'INTERNSHIP';                           // the value saved in the "type" column
  }

  validate() {
    super.validate();                              // first the common checks
    if (this.durationMonths !== null && (this.durationMonths < 1 || this.durationMonths > 12)) { // then the internship rule
      throw new AppError(400, 'Internship duration must be between 1 and 12 months');
    }
  }

  toRow() {
    return { ...super.toRow(), duration_months: this.durationMonths, paid: this.paid }; // common columns + internship columns
  }
}

class Hackathon extends Opportunity {              // concrete product 2
  constructor(data) {
    super(data);                                   // fills the common fields
    this.eventDate = data.event_date || null;      // the day of the hackathon, or empty
    this.maxTeamSize = data.max_team_size ? Number(data.max_team_size) : null; // maximum team size, or empty
  }

  getType() {
    return 'HACKATHON';
  }

  validate() {
    super.validate();                              // common checks
    if (this.eventDate && Date.parse(this.eventDate) < Date.parse(this.deadline)) { // the event cannot be before the registration deadline
      throw new AppError(400, 'The hackathon must happen after the registration deadline');
    }
  }

  toRow() {
    return { ...super.toRow(), event_date: this.eventDate, max_team_size: this.maxTeamSize }; // common + hackathon columns
  }
}

class Scholarship extends Opportunity {            // concrete product 3
  constructor(data) {
    super(data);                                   // fills the common fields
    this.country = (data.country || '').trim() || null; // country of study, or empty
    this.amount = data.amount ? Number(data.amount) : null; // amount of money, or empty
  }

  getType() {
    return 'SCHOLARSHIP';
  }

  validate() {
    super.validate();                              // common checks
    if (this.amount !== null && this.amount < 0) { // an amount cannot be negative
      throw new AppError(400, 'Scholarship amount cannot be negative');
    }
  }

  toRow() {
    return { ...super.toRow(), country: this.country, amount: this.amount }; // common + scholarship columns
  }
}

module.exports = { Opportunity, Internship, Hackathon, Scholarship }; // exports the 4 classes
