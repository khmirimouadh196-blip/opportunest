// Products of the Factory Method pattern.
// Opportunity is abstract (it cannot be created directly). Internship, Hackathon and Scholarship
// are the concrete products. Each type has its own extra fields and its own validation.
const AppError = require('../utils/AppError');

class Opportunity {
  constructor(data) {
    if (new.target === Opportunity) {
      throw new Error('Opportunity is abstract: create an Internship, Hackathon or Scholarship');
    }
    this.title = (data.title || '').trim();
    this.description = (data.description || '').trim();
    this.organization = (data.organization || '').trim();
    this.field = (data.field || '').trim();
    this.location = (data.location || '').trim();
    this.deadline = data.deadline;
    this.link = (data.link || '').trim();
  }

  // Abstract method: each subclass returns its type.
  getType() {
    throw new Error('getType() must be implemented by the subclass');
  }

  // Common checks for every type; subclasses add their own.
  validate() {
    if (!this.title) throw new AppError(400, 'Title is required');
    if (!this.organization) throw new AppError(400, 'Organization is required');
    if (!this.deadline || Number.isNaN(Date.parse(this.deadline))) {
      throw new AppError(400, 'A valid deadline is required');
    }
  }

  // Columns saved in the database. Columns of the other types stay empty (NULL).
  toRow() {
    return {
      type: this.getType(),
      title: this.title,
      description: this.description,
      organization: this.organization,
      field: this.field,
      location: this.location,
      deadline: this.deadline,
      link: this.link,
      duration_months: null,
      paid: null,
      event_date: null,
      max_team_size: null,
      country: null,
      amount: null,
    };
  }
}

class Internship extends Opportunity {
  constructor(data) {
    super(data);
    this.durationMonths = data.duration_months ? Number(data.duration_months) : null;
    this.paid = data.paid === true || data.paid === 'true' || data.paid === 1 || data.paid === '1';
  }

  getType() {
    return 'INTERNSHIP';
  }

  validate() {
    super.validate();
    if (this.durationMonths !== null && (this.durationMonths < 1 || this.durationMonths > 12)) {
      throw new AppError(400, 'Internship duration must be between 1 and 12 months');
    }
  }

  toRow() {
    return { ...super.toRow(), duration_months: this.durationMonths, paid: this.paid };
  }
}

class Hackathon extends Opportunity {
  constructor(data) {
    super(data);
    this.eventDate = data.event_date || null;
    this.maxTeamSize = data.max_team_size ? Number(data.max_team_size) : null;
  }

  getType() {
    return 'HACKATHON';
  }

  validate() {
    super.validate();
    if (this.eventDate && Date.parse(this.eventDate) < Date.parse(this.deadline)) {
      throw new AppError(400, 'The hackathon must happen after the registration deadline');
    }
  }

  toRow() {
    return { ...super.toRow(), event_date: this.eventDate, max_team_size: this.maxTeamSize };
  }
}

class Scholarship extends Opportunity {
  constructor(data) {
    super(data);
    this.country = (data.country || '').trim() || null;
    this.amount = data.amount ? Number(data.amount) : null;
  }

  getType() {
    return 'SCHOLARSHIP';
  }

  validate() {
    super.validate();
    if (this.amount !== null && this.amount < 0) {
      throw new AppError(400, 'Scholarship amount cannot be negative');
    }
  }

  toRow() {
    return { ...super.toRow(), country: this.country, amount: this.amount };
  }
}

module.exports = { Opportunity, Internship, Hackathon, Scholarship };
