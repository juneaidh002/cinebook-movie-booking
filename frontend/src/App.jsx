import { useEffect, useMemo, useState } from 'react';
import { Armchair, ArrowLeft, CalendarDays, Check, ChevronDown, Clapperboard, Clock3, Film, MapPin, Search, Ticket, Users, X } from 'lucide-react';

const API_BASE = import.meta.env.VITE_API_BASE_URL || 'http://127.0.0.1:8000';
const CITIES = ['All cities', 'Delhi', 'Mumbai', 'Bengaluru'];
const money = value => new Intl.NumberFormat('en-IN', { style: 'currency', currency: 'INR', maximumFractionDigits: 0 }).format(value || 0);

async function api(path, options = {}) {
  const response = await fetch(`${API_BASE}${path}`, {
    ...options,
    headers: { ...(options.body ? { 'Content-Type': 'application/json' } : {}), ...options.headers },
  });
  const payload = await response.json().catch(() => ({}));
  if (!response.ok) throw new Error(payload.detail || `Request failed (${response.status})`);
  return payload;
}

function App() {
  const [movies, setMovies] = useState([]);
  const [city, setCity] = useState('All cities');
  const [search, setSearch] = useState('');
  const [selectedMovie, setSelectedMovie] = useState(null);
  const [shows, setShows] = useState([]);
  const [selectedShow, setSelectedShow] = useState(null);
  const [seatData, setSeatData] = useState(null);
  const [selectedSeats, setSelectedSeats] = useState([]);
  const [userId, setUserId] = useState('USR-9032');
  const [booking, setBooking] = useState(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState('');

  useEffect(() => { loadMovies(); }, []);
  async function loadMovies() {
    setLoading(true); setError('');
    try { setMovies(await api('/movies/')); }
    catch (e) { setError(`Could not load movies. ${e.message}`); }
    finally { setLoading(false); }
  }
  const filteredMovies = useMemo(() => movies.filter(m => {
    const matchesCity = city === 'All cities' || (m.cities || []).includes(city);
    const matchesSearch = `${m.title || ''} ${(m.genres || []).join(' ')} ${m.language || ''}`.toLowerCase().includes(search.toLowerCase());
    return matchesCity && matchesSearch;
  }), [movies, city, search]);

  async function chooseMovie(movie) {
    setSelectedMovie(movie); setSelectedShow(null); setSeatData(null); setSelectedSeats([]); setBooking(null); setError(''); setLoading(true);
    try {
      const query = city === 'All cities' ? '' : `?city=${encodeURIComponent(city)}`;
      setShows(await api(`/movies/${encodeURIComponent(movie.id)}/shows${query}`));
    } catch (e) { setError(`Could not load showtimes. ${e.message}`); }
    finally { setLoading(false); }
  }
  async function chooseShow(show) {
    setSelectedShow(show); setSelectedSeats([]); setBooking(null); setError(''); setLoading(true);
    try { setSeatData(await api(`/shows/${encodeURIComponent(show.id)}/seats`)); }
    catch (e) { setError(`Could not load seats. ${e.message}`); }
    finally { setLoading(false); }
  }
  function toggleSeat(seat) {
    if (seat.status !== 'AVAILABLE') return;
    setSelectedSeats(current => current.includes(seat.seat) ? current.filter(s => s !== seat.seat) : [...current, seat.seat]);
  }
  const total = selectedSeats.reduce((sum, seatName) => {
    const seat = seatData?.seats.find(s => s.seat === seatName);
    return sum + (selectedShow?.prices?.[seat?.category] || 0);
  }, 0);
  async function confirmBooking() {
    if (!selectedShow || selectedSeats.length === 0 || !userId.trim()) return;
    setLoading(true); setError('');
    try {
      const result = await api('/bookings', { method: 'POST', body: JSON.stringify({ show_id: selectedShow.id, user_id: userId.trim(), seats: selectedSeats }) });
      setBooking(result); setSelectedSeats([]);
      const refreshed = await api(`/shows/${encodeURIComponent(selectedShow.id)}/seats`);
      setSeatData(refreshed);
    } catch (e) { setError(typeof e.message === 'string' ? e.message : 'Booking failed. Please try again.'); }
    finally { setLoading(false); }
  }
  function backToMovies() { setSelectedMovie(null); setSelectedShow(null); setSeatData(null); setBooking(null); setError(''); }
  function backToShows() { setSelectedShow(null); setSeatData(null); setSelectedSeats([]); setBooking(null); setError(''); }

  return <div className="app-shell">
    <header className="topbar"><button className="brand" onClick={backToMovies}><span className="brand-mark"><Clapperboard size={21}/></span><span>CINE<span className="accent">BOOK</span></span></button><div className="top-note"><span className="live-dot"/> YOUR NEXT MOVIE NIGHT STARTS HERE</div><button className="my-ticket" onClick={() => document.getElementById('booking-panel')?.scrollIntoView({ behavior: 'smooth' })}><Ticket size={17}/> Book tickets</button></header>
    <main>
      {!selectedMovie && <>
        <section className="hero"><div className="hero-copy"><div className="eyebrow"><span/> THE BIG SCREEN EXPERIENCE</div><h1>Stories worth<br/><em>showing up for.</em></h1><p>Find your movie. Pick your seats. Make it a night.</p><div className="hero-stats"><div><strong>{movies.length || '—'}</strong><span>Movies listed</span></div><i/><div><strong>3</strong><span>Cities</span></div><i/><div><strong>50</strong><span>Seats per show</span></div></div></div><div className="hero-art"><div className="poster-stack"><div className="poster poster-back"><span>THE</span><b>UNKNOWN</b><small>COMING SOON</small></div><div className="poster poster-front"><div className="poster-sun"/><span>YOUR SEAT</span><b>AWAITS.</b><small>ONE GREAT STORY AT A TIME</small></div></div><div className="hero-stamp"><Film size={18}/><span>NOW<br/>SHOWING</span></div></div></section>
        <section className="catalog"><div className="section-heading"><div><div className="eyebrow muted">PICK YOUR PICTURE</div><h2>Now showing <span>({filteredMovies.length})</span></h2></div><div className="filters"><label className="search-box"><Search size={17}/><input value={search} onChange={e => setSearch(e.target.value)} placeholder="Search movies or genres"/></label><label className="city-select"><MapPin size={16}/><select value={city} onChange={e => setCity(e.target.value)}>{CITIES.map(c => <option key={c}>{c}</option>)}</select><ChevronDown size={15}/></label></div></div>
          {error && <div className="error-banner"><X size={17}/>{error}</div>}{loading && <div className="loading-line">Loading movies…</div>}
          <div className="movie-grid">{filteredMovies.map((movie, index) => <article className="movie-card" key={movie.id} onClick={() => chooseMovie(movie)}><div className={`movie-art art-${index % 4}`}><span className="art-kicker">CINEBOOK PICK</span><div className="art-title">{movie.title}</div><div className="art-bottom"><span>{(movie.genres || []).slice(0, 2).join(' · ') || 'FEATURE FILM'}</span><span>↗</span></div><div className="art-orb"/></div><div className="movie-info"><div><h3>{movie.title}</h3><p>{movie.language || 'Language TBA'} <span>·</span> {movie.duration_min ? `${movie.duration_min} min` : 'Duration TBA'}</p></div><button className="round-arrow" aria-label={`View ${movie.title}`}><span>↗</span></button></div></article>)}</div>
          {!loading && filteredMovies.length === 0 && <div className="empty-state"><Film size={28}/><h3>No movies found</h3><p>Try another search or city.</p></div>}
        </section>
      </>}

      {selectedMovie && <section className="booking-flow"><button className="back-link" onClick={backToMovies}><ArrowLeft size={16}/> All movies</button><div className="flow-title"><div><div className="eyebrow muted">YOUR MOVIE NIGHT</div><h2>{selectedMovie.title}</h2><p>{selectedMovie.language} · {selectedMovie.duration_min} min · {selectedMovie.certification || 'Movie'}</p></div><div className="stepper"><span className="step active">1 <small>SHOW</small></span><i/><span className={`step ${selectedShow ? 'active' : ''}`}>2 <small>SEATS</small></span><i/><span className={`step ${booking ? 'active' : ''}`}>3 <small>DONE</small></span></div></div>
        {error && <div className="error-banner"><X size={17}/>{error}</div>}
        {!selectedShow && <div className="show-section"><h3><CalendarDays size={19}/> Select a showtime</h3>{loading ? <div className="loading-line">Loading showtimes…</div> : shows.length ? <div className="show-grid">{shows.map(show => <button className="show-card" key={show.id} onClick={() => chooseShow(show)}><span className="show-city"><MapPin size={14}/>{show.city}</span><strong><Clock3 size={18}/>{new Date(show.start_time).toLocaleString('en-IN', { hour: '2-digit', minute: '2-digit', hour12: true, timeZone: 'UTC' })}</strong><span>{new Date(show.start_time).toLocaleDateString('en-IN', { day: 'numeric', month: 'short', timeZone: 'UTC' })}</span><span className="choose-label">Choose seats →</span></button>)}</div> : <div className="empty-state"><CalendarDays size={26}/><p>No shows available for this selection.</p></div>}</div>}
        {selectedShow && seatData && <div className="seat-layout"><div className="seat-main"><div className="seat-heading"><div><h3><Armchair size={19}/> Choose your seats</h3><p>{selectedShow.city} · {new Date(selectedShow.start_time).toLocaleString('en-IN', { dateStyle: 'medium', timeStyle: 'short', timeZone: 'UTC' })} UTC</p></div><button className="text-button" onClick={backToShows}><ArrowLeft size={15}/> Change show</button></div><div className="screen-wrap"><div className="screen"/><span>SCREEN THIS WAY</span></div><div className="seat-legend"><span><i className="legend-seat available"/> Available</span><span><i className="legend-seat selected"/> Selected</span><span><i className="legend-seat booked"/> Booked</span></div><div className="seat-map">{['A','B','C','D','E'].map(row => <div className="seat-row" key={row}><span className="row-label">{row}</span><div className="seat-group">{seatData.seats.filter(s => s.seat.startsWith(row)).map(seat => <button key={seat.seat} title={`${seat.seat} · ${seat.category} · ${seat.status}`} disabled={seat.status !== 'AVAILABLE'} onClick={() => toggleSeat(seat)} className={`seat ${seat.status === 'BOOKED' ? 'booked' : selectedSeats.includes(seat.seat) ? 'selected' : 'available'} ${seat.category.toLowerCase()}`}>{seat.seat.slice(1)}</button>)}</div><span className="row-label">{row}</span></div>)}</div><div className="seat-prices"><span>PREMIUM <b>{money(selectedShow.prices?.PREMIUM)}</b></span><span>REGULAR <b>{money(selectedShow.prices?.REGULAR)}</b></span></div></div>
          <aside className="summary-card" id="booking-panel"><div className="summary-top"><span>YOUR ORDER</span><Ticket size={19}/></div><h3>{selectedMovie.title}</h3><p className="summary-meta"><MapPin size={14}/>{selectedShow.city}</p><p className="summary-meta"><Clock3 size={14}/>{new Date(selectedShow.start_time).toLocaleString('en-IN', { dateStyle: 'medium', timeStyle: 'short', timeZone: 'UTC' })} UTC</p><div className="summary-divider"/><label className="user-label">USER ID<input value={userId} onChange={e => setUserId(e.target.value)} placeholder="Enter seeded user ID"/></label><div className="selected-list"><span>SELECTED SEATS ({selectedSeats.length})</span><div>{selectedSeats.length ? selectedSeats.map(s => <b key={s}>{s}</b>) : <small>No seats selected yet</small>}</div></div><div className="summary-total"><span>Total amount</span><strong>{money(total)}</strong></div><button className="confirm-btn" disabled={!selectedSeats.length || !userId.trim() || loading} onClick={confirmBooking}>{loading ? 'Processing…' : <>Confirm booking <ArrowLeft size={17}/></>}</button><small className="secure-note"><Check size={13}/> Seats are reserved atomically by the backend</small></aside>
        </div>}
        {booking && <div className="success-card"><div className="success-icon"><Check size={28}/></div><div><div className="eyebrow">BOOKING CONFIRMED</div><h3>Your seats are waiting. Enjoy the show!</h3><p>Booking ID: <strong>{booking.booking_id}</strong> · {booking.seats.join(', ')} · {money(booking.amount)}</p></div><button onClick={backToMovies}>Browse more movies</button></div>}
      </section>}
    </main>
    <footer><span>© 2026 CINEBOOK</span><span>MADE FOR MOVIE LOVERS <span className="footer-star">✦</span></span><span>POWERED BY FASTAPI + MONGODB</span></footer>
  </div>;
}

export default App;
