// =====================================================================
// GLOBAL VARIABLES & CONFIG
// =====================================================================
const API_BASE = '/api';
let currentTab = 'dashboard';
let roomsData = [];
let customersData = [];
let staffData = [];
let bookingsData = [];

// =====================================================================
// INITIALIZATION
// =====================================================================
document.addEventListener('DOMContentLoaded', () => {
    // Tab menu setup
    const navButtons = document.querySelectorAll('.nav-btn');
    navButtons.forEach(btn => {
        btn.addEventListener('click', () => {
            const tabId = btn.getAttribute('data-tab');
            switchTab(tabId);
        });
    });

    // Setup modal button handlers
    document.getElementById('open-booking-modal-btn').addEventListener('click', () => openModal('booking-modal'));
    document.getElementById('open-add-room-modal-btn').addEventListener('click', () => openModal('room-modal'));
    document.getElementById('open-add-customer-modal-btn').addEventListener('click', () => openModal('customer-modal'));
    document.getElementById('open-add-staff-modal-btn').addEventListener('click', () => openModal('staff-modal'));

    // Forms submit handlers
    document.getElementById('room-form').addEventListener('submit', handleRoomSubmit);
    document.getElementById('customer-form').addEventListener('submit', handleCustomerSubmit);
    document.getElementById('staff-form').addEventListener('submit', handleStaffSubmit);
    document.getElementById('booking-form').addEventListener('submit', handleBookingSubmit);

    // Exception Test Button
    document.getElementById('run-conflict-test-btn').addEventListener('click', runDoubleBookingTest);

    // Quick Search for rooms
    document.getElementById('room-search').addEventListener('input', handleRoomSearch);

    // Initial load
    refreshAllData();
});

// =====================================================================
// DATA FETCHING & UI SYNCHRONIZATION
// =====================================================================
async function refreshAllData() {
    await Promise.all([
        fetchRooms(),
        fetchCustomers(),
        fetchStaff(),
        fetchBookings()
    ]);
    
    updateStatistics();
    populateSelectDropdowns();
}

async function fetchRooms() {
    try {
        const response = await fetch(`${API_BASE}/rooms`);
        const json = await response.json();
        if (json.status === 'success') {
            roomsData = json.data;
            renderRooms(roomsData);
        }
    } catch (err) {
        showToast("Xonalarni yuklashda xatolik yuz berdi!", "danger");
    }
}

async function fetchCustomers() {
    try {
        const response = await fetch(`${API_BASE}/people/customers`);
        const json = await response.json();
        if (json.status === 'success') {
            customersData = json.data;
            renderCustomers(customersData);
        }
    } catch (err) {
        showToast("Mijozlarni yuklashda xatolik yuz berdi!", "danger");
    }
}

async function fetchStaff() {
    try {
        const response = await fetch(`${API_BASE}/people/staff`);
        const json = await response.json();
        if (json.status === 'success') {
            staffData = json.data;
            renderStaff(staffData);
        }
    } catch (err) {
        showToast("Xodimlarni yuklashda xatolik yuz berdi!", "danger");
    }
}

async function fetchBookings() {
    try {
        const response = await fetch(`${API_BASE}/bookings`);
        const json = await response.json();
        if (json.status === 'success') {
            bookingsData = json.data;
            renderBookings(bookingsData);
            renderDashboardBookings(bookingsData.slice(0, 5)); // show latest 5
        }
    } catch (err) {
        showToast("Band qilishlarni yuklashda xatolik yuz berdi!", "danger");
    }
}

// =====================================================================
// RENDER METHODS
// =====================================================================
function renderRooms(rooms) {
    const grid = document.getElementById('rooms-grid-container');
    grid.innerHTML = '';

    if (rooms.length === 0) {
        grid.innerHTML = `<div class="panel flex-1" style="grid-column: 1/-1; padding: 40px; text-align: center; color: var(--text-secondary);">
            <i class="fa-solid fa-bed" style="font-size: 40px; margin-bottom: 16px; color: var(--text-muted);"></i>
            <p>Hech qanday xona topilmadi.</p>
        </div>`;
        return;
    }

    rooms.forEach(room => {
        const card = document.createElement('div');
        card.className = 'room-card';
        
        let typeBadge = '';
        if (room.room_type === 'Standard') typeBadge = '<span class="badge badge-info">Standard</span>';
        else if (room.room_type === 'Deluxe') typeBadge = '<span class="badge badge-primary">Deluxe</span>';
        else if (room.room_type === 'Suite') typeBadge = '<span class="badge badge-success">Suite</span>';

        const priceFormatted = new Intl.NumberFormat('uz-UZ').format(room.price_per_night);

        // Check if room is currently booked today
        const isBookedNow = isRoomBookedToday(room.room_id);
        const statusBadge = isBookedNow 
            ? '<span class="badge badge-danger"><i class="fa-solid fa-circle"></i> Band</span>'
            : '<span class="badge badge-success"><i class="fa-solid fa-circle"></i> Bo\'sh</span>';

        // Custom amenities depending on polymorphic room types
        const amenitiesHTML = room.amenities.map(a => `<span class="amenity-tag">${a}</span>`).join('');

        card.innerHTML = `
            <div class="room-card-header">
                <div class="room-badge-row">
                    ${typeBadge}
                    ${statusBadge}
                </div>
                <h3 class="room-number-title">${room.room_number}-xona <span>(Sig'imi: ${room.capacity} kishi)</span></h3>
            </div>
            <div class="room-card-body">
                <div class="room-price-tag">${priceFormatted} <span>UZS / kecha</span></div>
                <div class="room-details-list">
                    <div class="room-detail-item">
                        <i class="fa-solid fa-user-group"></i>
                        <span>Maksimal sig'im: ${room.capacity} kishi</span>
                    </div>
                    <div class="room-detail-item">
                        <i class="fa-solid fa-wand-magic-sparkles"></i>
                        <span>Qulayliklar:</span>
                    </div>
                </div>
                <div class="amenities-tags">
                    ${amenitiesHTML}
                </div>
            </div>
            <div class="room-card-footer">
                <button class="btn btn-outline btn-block btn-xs" onclick="quickBookRoom('${room.room_id}', '${room.room_number}')" ${isBookedNow ? 'disabled' : ''}>
                    ${isBookedNow ? 'Band qilingan' : '<i class="fa-solid fa-calendar-plus"></i> Band qilish'}
                </button>
            </div>
        `;
        grid.appendChild(card);
    });
}

function renderCustomers(customers) {
    const tbody = document.getElementById('customers-table-body');
    tbody.innerHTML = '';

    if (customers.length === 0) {
        tbody.innerHTML = `<tr><td colspan="3" style="text-align: center; color: var(--text-muted); padding: 30px;">Mijozlar mavjud emas</td></tr>`;
        return;
    }

    customers.forEach(cust => {
        const tr = document.createElement('tr');
        tr.innerHTML = `
            <td><strong>${cust.full_name}</strong></td>
            <td>
                <div><i class="fa-solid fa-envelope" style="font-size:12px; color:var(--text-muted)"></i> ${cust.email}</div>
                <div style="margin-top:4px"><i class="fa-solid fa-phone" style="font-size:12px; color:var(--text-muted)"></i> ${cust.phone}</div>
            </td>
            <td><code style="font-weight:600; color:var(--secondary)">${cust.passport_id}</code></td>
        `;
        tbody.appendChild(tr);
    });
}

function renderStaff(staff) {
    const tbody = document.getElementById('staff-table-body');
    tbody.innerHTML = '';

    if (staff.length === 0) {
        tbody.innerHTML = `<tr><td colspan="4" style="text-align: center; color: var(--text-muted); padding: 30px;">Xodimlar mavjud emas</td></tr>`;
        return;
    }

    staff.forEach(item => {
        const tr = document.createElement('tr');
        const salaryFormatted = new Intl.NumberFormat('uz-UZ').format(item.salary);
        tr.innerHTML = `
            <td><strong>${item.full_name}</strong></td>
            <td><span class="badge badge-primary">${item.position}</span></td>
            <td>
                <div><i class="fa-solid fa-envelope" style="font-size:12px; color:var(--text-muted)"></i> ${item.email}</div>
                <div style="margin-top:4px"><i class="fa-solid fa-phone" style="font-size:12px; color:var(--text-muted)"></i> ${item.phone}</div>
            </td>
            <td><strong style="color:var(--success)">${salaryFormatted} UZS</strong></td>
        `;
        tbody.appendChild(tr);
    });
}

function renderBookings(bookings) {
    const tbody = document.getElementById('bookings-table-body');
    tbody.innerHTML = '';

    if (bookings.length === 0) {
        tbody.innerHTML = `<tr><td colspan="9" style="text-align: center; color: var(--text-muted); padding: 40px;">Band qilishlar ro'yxati bo'sh</td></tr>`;
        return;
    }

    bookings.forEach(b => {
        const tr = document.createElement('tr');
        const totalFormatted = new Intl.NumberFormat('uz-UZ').format(b.total_price);
        const staffName = b.staff ? b.staff.full_name : '<span style="color:var(--text-muted)">Sayt orqali</span>';
        
        let typeBadge = '';
        if (b.room.room_type === 'Standard') typeBadge = '<span class="badge badge-xs badge-info">Standard</span>';
        else if (b.room.room_type === 'Deluxe') typeBadge = '<span class="badge badge-xs badge-primary">Deluxe</span>';
        else if (b.room.room_type === 'Suite') typeBadge = '<span class="badge badge-xs badge-success">Suite</span>';

        tr.innerHTML = `
            <td><code>#BK-${b.booking_id}</code></td>
            <td><strong>${b.customer.full_name}</strong></td>
            <td><strong>${b.room.room_number}-xona</strong></td>
            <td>${typeBadge}</td>
            <td>
                <div style="font-size: 13px; font-weight:600;"><i class="fa-solid fa-plane-arrival" style="color:var(--success)"></i> ${b.start_date}</div>
                <div style="font-size: 13px; font-weight:600; margin-top:2px"><i class="fa-solid fa-plane-departure" style="color:var(--danger)"></i> ${b.end_date}</div>
            </td>
            <td><strong>${b.total_days} kun</strong></td>
            <td><strong style="color:var(--secondary)">${totalFormatted} UZS</strong></td>
            <td>${staffName}</td>
            <td>
                <button class="btn btn-outline btn-xs" style="color:var(--danger); border-color:rgba(239,71,111,0.3)" onclick="cancelBooking(${b.booking_id})">
                    <i class="fa-solid fa-trash-can"></i> Bekor qilish
                </button>
            </td>
        `;
        tbody.appendChild(tr);
    });
}

function renderDashboardBookings(bookings) {
    const tbody = document.getElementById('dashboard-bookings-table');
    tbody.innerHTML = '';

    if (bookings.length === 0) {
        tbody.innerHTML = `<tr><td colspan="6" style="text-align: center; color: var(--text-muted); padding: 20px;">Buyurtmalar mavjud emas</td></tr>`;
        return;
    }

    bookings.forEach(b => {
        const tr = document.createElement('tr');
        const priceFormatted = new Intl.NumberFormat('uz-UZ').format(b.total_price);
        
        // simple status badge: active vs past based on date
        const todayStr = new Date().toISOString().split('T')[0];
        let statusHTML = '';
        if (b.end_date < todayStr) {
            statusHTML = '<span class="badge badge-warning">Tugallangan</span>';
        } else {
            statusHTML = '<span class="badge badge-success">Faol</span>';
        }

        tr.innerHTML = `
            <td><strong>${b.customer.full_name}</strong></td>
            <td><strong>${b.room.room_number}-xona</strong></td>
            <td><code>${b.start_date}</code></td>
            <td><code>${b.end_date}</code></td>
            <td><strong style="color:var(--secondary)">${priceFormatted} UZS</strong></td>
            <td>${statusHTML}</td>
        `;
        tbody.appendChild(tr);
    });
}

// =====================================================================
// UTILS & STATS UPDATERS
// =====================================================================
function updateStatistics() {
    document.getElementById('stat-total-rooms').textContent = roomsData.length;
    
    // Active bookings = bookings that haven't ended yet
    const todayStr = new Date().toISOString().split('T')[0];
    const activeBookings = bookingsData.filter(b => b.end_date >= todayStr).length;
    document.getElementById('stat-active-bookings').textContent = activeBookings;
    
    document.getElementById('stat-total-customers').textContent = customersData.length;
    
    const totalRev = bookingsData.reduce((sum, b) => sum + b.total_price, 0);
    const revFormatted = new Intl.NumberFormat('uz-UZ').format(totalRev) + ' UZS';
    document.getElementById('stat-total-revenue').textContent = revFormatted;
}

function isRoomBookedToday(roomId) {
    const todayStr = new Date().toISOString().split('T')[0];
    return bookingsData.some(b => b.room.room_id === roomId && b.start_date <= todayStr && b.end_date >= todayStr);
}

function populateSelectDropdowns() {
    // 1. Booking Room select
    const roomSelect = document.getElementById('booking-room-select');
    roomSelect.innerHTML = '<option value="">-- Tanlang --</option>';
    roomsData.forEach(r => {
        const option = document.createElement('option');
        option.value = r.room_id;
        option.textContent = `${r.room_number}-xona (${r.room_type} - ${new Intl.NumberFormat('uz-UZ').format(r.price_per_night)} UZS/kun)`;
        roomSelect.appendChild(option);
    });

    // 2. Booking Customer select
    const custSelect = document.getElementById('booking-customer-select');
    custSelect.innerHTML = '<option value="">-- Tanlang --</option>';
    customersData.forEach(c => {
        const option = document.createElement('option');
        option.value = c.id;
        option.textContent = `${c.full_name} (${c.passport_id})`;
        custSelect.appendChild(option);
    });

    // 3. Booking Staff select
    const staffSelect = document.getElementById('booking-staff-select');
    staffSelect.innerHTML = '<option value="">-- Tanlang --</option>';
    staffData.forEach(s => {
        const option = document.createElement('option');
        option.value = s.id;
        option.textContent = `${s.full_name} (${s.position})`;
        staffSelect.appendChild(option);
    });
}

// =====================================================================
// FORM HANDLERS
// =====================================================================
async function handleRoomSubmit(e) {
    e.preventDefault();
    
    const number = document.getElementById('room-number-input').value;
    const type = document.getElementById('room-type-select').value;
    const price = parseFloat(document.getElementById('room-price-input').value);
    const capacity = parseInt(document.getElementById('room-capacity-input').value);
    
    let extra_info = null;
    if (type === 'Deluxe') {
        const minibar = document.getElementById('room-minibar-checkbox').checked;
        extra_info = JSON.stringify({ has_mini_bar: minibar });
    } else if (type === 'Suite') {
        const roomsCount = parseInt(document.getElementById('room-rooms-count').value);
        extra_info = JSON.stringify({ rooms_count: roomsCount });
    }

    try {
        const res = await fetch(`${API_BASE}/rooms`, {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({
                room_number: number,
                price_per_night: price,
                capacity: capacity,
                room_type: type,
                extra_info: extra_info
            })
        });

        const json = await res.json();
        if (res.ok) {
            showToast(json.message, 'success');
            closeModal('room-modal');
            document.getElementById('room-form').reset();
            refreshAllData();
        } else {
            showToast(json.detail || "Xona qo'shishda xatolik!", 'danger');
        }
    } catch (err) {
        showToast("Server bilan bog'lanishda xatolik!", 'danger');
    }
}

async function handleCustomerSubmit(e) {
    e.preventDefault();
    
    const name = document.getElementById('cust-name-input').value;
    const email = document.getElementById('cust-email-input').value;
    const phone = document.getElementById('cust-phone-input').value;
    const passport = document.getElementById('cust-passport-input').value;

    try {
        const res = await fetch(`${API_BASE}/people/customers`, {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({
                full_name: name,
                email: email,
                phone: phone,
                passport_id: passport
            })
        });

        const json = await res.json();
        if (res.ok) {
            showToast(json.message, 'success');
            closeModal('customer-modal');
            document.getElementById('customer-form').reset();
            refreshAllData();
        } else {
            showToast(json.detail || "Mijoz qo'shishda xatolik!", 'danger');
        }
    } catch (err) {
        showToast("Server bilan bog'lanishda xatolik!", 'danger');
    }
}

async function handleStaffSubmit(e) {
    e.preventDefault();
    
    const name = document.getElementById('staff-name-input').value;
    const email = document.getElementById('staff-email-input').value;
    const phone = document.getElementById('staff-phone-input').value;
    const position = document.getElementById('staff-position-input').value;
    const salary = parseFloat(document.getElementById('staff-salary-input').value);

    try {
        const res = await fetch(`${API_BASE}/people/staff`, {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({
                full_name: name,
                email: email,
                phone: phone,
                position: position,
                salary: salary
            })
        });

        const json = await res.json();
        if (res.ok) {
            showToast(json.message, 'success');
            closeModal('staff-modal');
            document.getElementById('staff-form').reset();
            refreshAllData();
        } else {
            showToast(json.detail || "Xodim qo'shishda xatolik!", 'danger');
        }
    } catch (err) {
        showToast("Server bilan bog'lanishda xatolik!", 'danger');
    }
}

async function handleBookingSubmit(e) {
    e.preventDefault();
    
    const roomId = parseInt(document.getElementById('booking-room-select').value);
    const customerId = parseInt(document.getElementById('booking-customer-select').value);
    const start = document.getElementById('booking-start-date').value;
    const end = document.getElementById('booking-end-date').value;
    
    const staffVal = document.getElementById('booking-staff-select').value;
    const staffId = staffVal ? parseInt(staffVal) : null;

    try {
        const res = await fetch(`${API_BASE}/bookings`, {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({
                room_id: roomId,
                customer_id: customerId,
                staff_id: staffId,
                start_date: start,
                end_date: end
            })
        });

        const json = await res.json();
        if (res.ok) {
            showToast(json.message, 'success');
            closeModal('booking-modal');
            document.getElementById('booking-form').reset();
            document.getElementById('price-calc-box').classList.add('hidden');
            refreshAllData();
            switchTab('bookings');
        } else {
            // Check for custom Exception Handling returned from backend
            if (json.detail && json.detail.error_type === 'RoomAlreadyBookedException') {
                showToast(`[XATO] Xona band! ${json.detail.message}`, 'danger');
            } else {
                showToast(json.detail ? (json.detail.message || json.detail) : "Band qilishda xatolik!", 'danger');
            }
        }
    } catch (err) {
        showToast("Server bilan bog'lanishda xatolik!", 'danger');
    }
}

async function cancelBooking(id) {
    if (!confirm("Haqiqatan ham ushbu band qilishni bekor qilmoqchimisiz?")) return;
    
    try {
        const res = await fetch(`${API_BASE}/bookings/${id}`, {
            method: 'DELETE'
        });
        const json = await res.json();
        if (res.ok) {
            showToast(json.message, 'success');
            refreshAllData();
        } else {
            showToast(json.detail || "Bekor qilishda xatolik!", 'danger');
        }
    } catch (err) {
        showToast("Server bilan bog'lanishda xatolik!", 'danger');
    }
}

// =====================================================================
// OOP & EXCEPTION HANDLING DOUBLE-BOOKING DEMO TEST
// =====================================================================
async function runDoubleBookingTest() {
    const testResultBox = document.getElementById('test-result-box');
    testResultBox.className = 'test-result-box'; // reset classes
    testResultBox.innerHTML = `
        <div style="display:flex; align-items:center; gap:12px; color:var(--warning)">
            <i class="fa-solid fa-spinner fa-spin" style="font-size:20px"></i>
            <span>Tizimda 2-marta band qilish urinishi yuborilmoqda...</span>
        </div>
    `;
    testResultBox.classList.remove('hidden');

    // Seed/Ensure the overlap dates
    // Room 101 has ID 1 by default, Customer Madina Aliyeva is ID 4, staff is ID 1
    // Conflicting request: Room 101, Customer Madina, from 2026-05-25 to 2026-05-27
    // This conflicts with seeded Booking (ID 1: Room 101 from 2026-05-24 to 2026-05-26) due to overlap on 25th!
    
    setTimeout(async () => {
        try {
            const res = await fetch(`${API_BASE}/bookings`, {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify({
                    room_id: 1, // Room 101
                    customer_id: 4, // Madina Sobirova
                    staff_id: 1, // Oybek B.
                    start_date: '2026-05-25',
                    end_date: '2026-05-27'
                })
            });

            const json = await res.json();
            
            if (res.status === 400 && json.detail && json.detail.error_type === 'RoomAlreadyBookedException') {
                // EXCEPTION SUCCESSFULLY TRIGGERED AND CAUGHT!
                testResultBox.classList.add('error');
                testResultBox.innerHTML = `
                    <div class="exception-title-row">
                        <strong style="color:var(--danger); font-size:16px"><i class="fa-solid fa-shield-halved"></i> Istisno (Exception) muvaffaqiyatli tutildi!</strong>
                        <span class="exception-badge">${json.detail.error_type}</span>
                    </div>
                    <p style="margin: 8px 0 16px 0; color:var(--text-primary); background:rgba(0,0,0,0.2); padding:12px; border-radius:8px; border:1px solid rgba(239,71,111,0.2)">
                        <strong>Tizim qaytargan xabar:</strong><br>
                        <code style="color:#ffd166; font-size:12px; display:block; margin-top:4px;">${json.detail.message}</code>
                    </p>
                    <div style="font-size:12px; color:var(--text-secondary)">
                        <i class="fa-solid fa-circle-check text-green"></i> 
                        <strong>Xulosa:</strong> Tizim OYT tamoyillaridan foydalangan holda, bir xonani bir vaqtda 2 marta band qilinishini muvaffaqiyatli to'sdi va mos keladigan sanalarda bandlik xatoligini (RoomAlreadyBookedException) vujudga keltirdi.
                    </div>
                `;
                showToast("Double-booking testi kutilgandek Exception yuzaga keltirdi!", "info");
            } else if (res.ok) {
                // It actually booked? That means conflict didn't trigger, maybe initial booking was deleted. Let's explain.
                testResultBox.classList.add('success');
                testResultBox.innerHTML = `
                    <strong style="color:var(--success)"><i class="fa-solid fa-circle-check"></i> Test yakunlandi, lekin xona muvaffaqiyatli band qilindi!</strong>
                    <p style="margin-top:8px">101-xona ushbu sanalarda band bo'lmagani uchun muvaffaqiyatli ro'yxatga olindi. Iltimos, konflikt yuzaga kelishi uchun 101-xonani 2026-05-24 dan 2026-05-26 gacha band qilinganligiga ishonch hosil qiling va qayta urinib ko'ring.</p>
                `;
                refreshAllData();
            } else {
                testResultBox.classList.add('error');
                testResultBox.innerHTML = `
                    <strong style="color:var(--danger)"><i class="fa-solid fa-circle-xmark"></i> Boshqa xatolik yuz berdi:</strong>
                    <p style="margin-top:8px; font-family:monospace">${json.detail ? (json.detail.message || JSON.stringify(json.detail)) : "Noma'lum xatolik"}</p>
                `;
            }
        } catch (err) {
            testResultBox.classList.add('error');
            testResultBox.innerHTML = `
                <strong style="color:var(--danger)"><i class="fa-solid fa-triangle-exclamation"></i> Aloqa xatoligi:</strong>
                <p style="margin-top:8px">Server bilan aloqa o'rnatish imkoni bo'lmadi.</p>
            `;
        }
    }, 1200);
}

// =====================================================================
// INTERACTIVE UI UTILS (MODALS, TABS, SEARCH, TOASTS)
// =====================================================================
function switchTab(tabId) {
    // Remove active class from buttons & panes
    document.querySelectorAll('.nav-btn').forEach(btn => btn.classList.remove('active'));
    document.querySelectorAll('.tab-pane').forEach(pane => pane.classList.remove('active'));

    // Set active button & pane
    const activeBtn = document.querySelector(`.nav-btn[data-tab="${tabId}"]`);
    if (activeBtn) activeBtn.classList.add('active');
    
    const activePane = document.getElementById(`tab-${tabId}`);
    if (activePane) activePane.classList.add('active');

    currentTab = tabId;

    // Update Header titles dynamically
    const title = document.getElementById('page-title');
    const desc = document.getElementById('page-desc');

    if (tabId === 'dashboard') {
        title.textContent = "Boshqaruv paneli";
        desc.textContent = "Tizim holati va umumiy statistika";
    } else if (tabId === 'rooms') {
        title.textContent = "Xonalar katalogi";
        desc.textContent = "Mehmonxonadagi barcha mavjud xonalar ro'yxati va holati";
    } else if (tabId === 'bookings') {
        title.textContent = "Band qilishlar ro'yxati";
        desc.textContent = "Mijozlarning xonalarni band qilish yozuvlari jurnali";
    } else if (tabId === 'users') {
        title.textContent = "Tizim foydalanuvchilari";
        desc.textContent = "Tizimdagi barcha mijozlar va xodimlar ro'yxatini boshqarish";
    } else if (tabId === 'exception-test') {
        title.textContent = "OOP va Exception Test";
        desc.textContent = "OYT tamoyillari va Exception Handling ish faoliyatini amaliy tekshirish";
    }
}

function openModal(modalId) {
    document.getElementById(modalId).classList.add('active');
}

function closeModal(modalId) {
    document.getElementById(modalId).classList.remove('active');
}

function quickBookRoom(roomId, roomNumber) {
    openModal('booking-modal');
    document.getElementById('booking-room-select').value = roomId;
    calculateBookingPrice();
}

function toggleRoomTypeFields() {
    const type = document.getElementById('room-type-select').value;
    const deluxeGroup = document.getElementById('deluxe-extra-group');
    const suiteGroup = document.getElementById('suite-extra-group');

    deluxeGroup.classList.add('hidden');
    suiteGroup.classList.add('hidden');

    if (type === 'Deluxe') {
        deluxeGroup.classList.remove('hidden');
    } else if (type === 'Suite') {
        suiteGroup.classList.remove('hidden');
    }
}

function calculateBookingPrice() {
    const roomId = parseInt(document.getElementById('booking-room-select').value);
    const startStr = document.getElementById('booking-start-date').value;
    const endStr = document.getElementById('booking-end-date').value;
    const priceBox = document.getElementById('price-calc-box');

    if (!roomId || !startStr || !endStr) {
        priceBox.classList.add('hidden');
        return;
    }

    const room = roomsData.find(r => r.room_id === roomId);
    if (!room) return;

    const start = new Date(startStr);
    const end = new Date(endStr);

    if (start >= end) {
        priceBox.classList.remove('hidden');
        document.getElementById('price-calc-days').textContent = "Kelish ketishdan avval bo'lishi shart!";
        document.getElementById('price-calc-total').textContent = "0 UZS";
        return;
    }

    const millisecondsDiff = end - start;
    const days = Math.ceil(millisecondsDiff / (1000 * 60 * 60 * 24));
    const totalPrice = days * room.price_per_night;

    document.getElementById('price-calc-days').textContent = `${days} kecha x ${new Intl.NumberFormat('uz-UZ').format(room.price_per_night)} UZS`;
    document.getElementById('price-calc-total').textContent = `${new Intl.NumberFormat('uz-UZ').format(totalPrice)} UZS`;
    priceBox.classList.remove('hidden');
}

function handleRoomSearch(e) {
    const query = e.target.value.toLowerCase().trim();
    if (!query) {
        renderRooms(roomsData);
        return;
    }
    const filtered = roomsData.filter(r => r.room_number.includes(query) || r.room_type.toLowerCase().includes(query));
    renderRooms(filtered);
}

// Custom Toast notification utility
function showToast(message, type = 'success') {
    const container = document.getElementById('toast-container');
    const toast = document.createElement('div');
    toast.className = `toast ${type}`;
    
    let icon = '<i class="fa-solid fa-circle-check toast-icon"></i>';
    if (type === 'danger') icon = '<i class="fa-solid fa-circle-exclamation toast-icon"></i>';
    else if (type === 'info') icon = '<i class="fa-solid fa-circle-info toast-icon"></i>';

    toast.innerHTML = `
        ${icon}
        <div class="toast-message">${message}</div>
        <button class="toast-close" onclick="this.parentElement.remove()">&times;</button>
    `;

    container.appendChild(toast);

    // Auto remove after 5 seconds
    setTimeout(() => {
        if (toast.parentElement) {
            toast.style.opacity = '0';
            toast.style.transform = 'translateX(50px)';
            setTimeout(() => toast.remove(), 300);
        }
    }, 5000);
}
