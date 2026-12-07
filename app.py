import re
import pandas as pd
import streamlit as st

from database import init_db, authenticate_user, add_user


def halaman_login():
    st.title("♻️ Sistem Pengelolaan Sampah")
    st.caption("Silakan login atau buat akun baru.")

    if st.session_state.logged_in:
        st.success(f"Anda login sebagai {st.session_state.username}.")
        if st.button("Logout"):
            st.session_state.logged_in = False
            st.session_state.username = ""
            st.rerun()
        return

    tab_login, tab_register = st.tabs(["🔐 Login", "📝 Buat Akun Baru"])

    with tab_login:
        with st.form("login_form"):
            username = st.text_input("Username")
            password = st.text_input("Password", type="password")
            kirim = st.form_submit_button("Login", type="primary", width="stretch")
        if kirim:
            user = authenticate_user(username.strip(), password)
            if user:
                st.session_state.logged_in = True
                st.session_state.username = user["username"]
                st.rerun()
            else:
                st.error("Username atau password salah.")

    with tab_register:
        with st.form("register_form", clear_on_submit=True):
            u = st.text_input("Buat Username")
            p = st.text_input("Buat Password", type="password")
            c = st.text_input("Konfirmasi Password", type="password")
            daftar = st.form_submit_button("Buat Akun Baru", type="primary", width="stretch")
        if daftar:
            if len(u.strip()) < 3:
                st.error("Username minimal 3 karakter.")
            elif len(p) < 6:
                st.error("Password minimal 6 karakter.")
            elif p != c:
                st.error("Konfirmasi password tidak cocok.")
            elif add_user(u.strip(), p, "petugas"):
                st.success("Akun berhasil dibuat! Silakan login.")
            else:
                st.error("Username sudah digunakan.")


def halaman_pemilahan():
    st.title("🚮 Pemilahan Sampah")
    st.write("Pilih jenis sampah yang ingin dipilah.")

    nama = st.text_input("Nama Sampah")
    jenis = st.selectbox("Jenis Sampah", ["Organik", "Anorganik", "B3"])
    berat = st.number_input("Berat (kg)", min_value=0.1, max_value=50.0, value=1.0, step=0.1)

    if jenis == "Organik":
        st.success("🌱 Organik: sisa makanan, daun, kulit buah.")
    elif jenis == "Anorganik":
        st.info("♻️ Anorganik: plastik, kertas, kaleng.")
    else:
        st.warning("⚠️ B3: baterai, lampu, obat kedaluwarsa.")

    if st.button("Catat Sampah"):
        if not nama.strip():
            st.error("Nama sampah harus diisi!")
        else:
            st.session_state.riwayat_sampah.append(
                {"Nama": nama.strip(), "Jenis": jenis, "Berat (kg)": berat}
            )
            st.session_state.kapasitas[jenis] = min(
                100, st.session_state.kapasitas[jenis] + int(berat * 5)
            )
            st.success("Sampah berhasil dicatat!")

    st.subheader("Kapasitas Tempat Sampah")
    for j, persen in st.session_state.kapasitas.items():
        st.write(f"{j}: {persen}%")
        st.progress(persen / 100)

    st.subheader("Riwayat Pemilahan")
    if st.session_state.riwayat_sampah:
        st.table(st.session_state.riwayat_sampah)
    else:
        st.info("Belum ada riwayat.")


def halaman_notifikasi():
    st.title("🗑️ Notifikasi Sampah Penuh")
    batas = st.slider("Batas penuh (%)", 50, 100, 80)
    data = pd.DataFrame({"Lokasi": ["Blok A", "Blok B"], "Isi (%)": [92, 45]})
    data = st.data_editor(data, hide_index=True, width="stretch")
    penuh = data[data["Isi (%)"] >= batas]

    c1, c2 = st.columns(2)
    c1.metric("Total Tempat Sampah", len(data))
    c2.metric("Sudah Penuh", len(penuh))

    for _, r in penuh.iterrows():
        st.error(f"🚨 {r['Lokasi']} penuh ({r['Isi (%)']}%)")
    st.bar_chart(data.set_index("Lokasi"))


def halaman_jadwal():
    st.title("🚛 Jadwal Pengangkutan Sampah")

    c1, c2, c3, c4, c5 = st.columns(5)
    hari = c1.selectbox("Hari", ["Senin", "Selasa", "Rabu", "Kamis", "Jumat", "Sabtu", "Minggu"])
    jam = c2.text_input("Jam", "07:00")
    jenis = c3.selectbox("Jenis", ["Organik", "Anorganik", "B3"])
    blok = c4.text_input("Blok", "Blok A")
    petugas = c5.text_input("Petugas", "Budi")

    if st.button("Tambah Jadwal"):
        if not re.fullmatch(r"([01]\d|2[0-3]):[0-5]\d", jam.strip()):
            st.error("Format jam harus HH:MM, contoh 07:00.")
        elif not blok.strip() or not petugas.strip():
            st.error("Blok dan petugas wajib diisi.")
        else:
            st.session_state.jadwal.append(
                {"Hari": hari, "Jam": jam.strip(), "Jenis": jenis,
                 "Blok": blok.strip(), "Petugas": petugas.strip()}
            )
            st.success("Jadwal ditambahkan!")

    st.divider()
    pilih = st.radio("Pilih Jenis Sampah:", ["Semua", "Organik", "Anorganik", "B3"], horizontal=True)
    df = pd.DataFrame(st.session_state.jadwal)
    if pilih != "Semua":
        df = df[df["Jenis"] == pilih]
    st.dataframe(df, width="stretch", hide_index=True)


def main():
    st.set_page_config(page_title="Aplikasi Pengelolaan Sampah", page_icon="♻️", layout="centered")
    init_db()

    defaults = {
        "logged_in": False,
        "username": "",
        "riwayat_sampah": [],
        "kapasitas": {"Organik": 0, "Anorganik": 0, "B3": 0},
        "jadwal": [
            {"Hari": "Senin", "Jam": "07:00", "Jenis": "Organik", "Blok": "Blok A", "Petugas": "Budi"},
            {"Hari": "Selasa", "Jam": "07:00", "Jenis": "Anorganik", "Blok": "Blok B", "Petugas": "Andi"},
            {"Hari": "Kamis", "Jam": "08:00", "Jenis": "B3", "Blok": "Semua Blok", "Petugas": "Siti"},
        ],
    }
    for k, v in defaults.items():
        if k not in st.session_state:
            st.session_state[k] = v

    menu = st.sidebar.radio(
        "Fitur Pada Aplikasi Kami",
        ["Login", "Pemilahan Sampah", "Notifikasi Sampah Penuh", "Jadwal Pengangkutan Sampah"],
    )

    if menu == "Login":
        halaman_login()
        return

    if not st.session_state.logged_in:
        st.warning("Silakan login terlebih dahulu di menu Login.")
        return

    if menu == "Pemilahan Sampah":
        halaman_pemilahan()
    elif menu == "Notifikasi Sampah Penuh":
        halaman_notifikasi()
    else:
        halaman_jadwal()


main()
