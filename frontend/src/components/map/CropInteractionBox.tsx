import React, { useEffect, useState } from 'react';
import {
  ChatBubbleLeftRightIcon,
  PlusCircleIcon,
  PencilSquareIcon,
  PaperAirplaneIcon,
  CheckCircleIcon,
  ExclamationCircleIcon,
} from '@heroicons/react/24/outline';
import { cropsService } from '../../services/crops.service';
import { useAuth } from '../../hooks/useAuth';
import { useToast } from '../../contexts/ToastContext';
import type {
  CropCheckResponse,
  CropCriteriaRead,
  CropInteractionRead,
  GeoJSONFeature,
} from '../../types/api.types';

interface CropInteractionBoxProps {
  selectedFeature: GeoJSONFeature | null;
  onCropCatalogUpdated?: () => void;
}

export const CropInteractionBox: React.FC<CropInteractionBoxProps> = ({
  selectedFeature,
  onCropCatalogUpdated,
}) => {
  const { user } = useAuth();
  const { showToast } = useToast();
  const isExpert = user?.role === 'expert' || user?.role === 'admin';
  const areaId = selectedFeature?.properties?.id;

  const [crops, setCrops] = useState<CropCriteriaRead[]>([]);
  const [selectedCropKey, setSelectedCropKey] = useState<string>('jagung');
  const [userNote, setUserNote] = useState<string>('');
  const [isChecking, setIsChecking] = useState(false);
  const [checkResult, setCheckResult] = useState<CropCheckResponse | null>(null);
  const [history, setHistory] = useState<CropInteractionRead[]>([]);

  // Form Tambah / Edit Komoditas
  const [formMode, setFormMode] = useState<'none' | 'create' | 'edit'>('none');
  const [cropLabel, setCropLabel] = useState('');
  const [phMin, setPhMin] = useState('5.5');
  const [phMax, setPhMax] = useState('7.0');
  const [nMin, setNMin] = useState('3.5');
  const [pMin, setPMin] = useState('10.0');
  const [kMin, setKMin] = useState('150.0');
  const [sourceRef, setSourceRef] = useState('Input Pengguna / Pakar');
  const [isSavingCrop, setIsSavingCrop] = useState(false);

  const loadCrops = async () => {
    try {
      const list = await cropsService.listCrops();
      setCrops(list);
      if (list.length > 0 && !list.some((c) => c.crop_key === selectedCropKey)) {
        setSelectedCropKey(list[0].crop_key);
      }
    } catch (err) {
      console.error('Failed to load crops:', err);
    }
  };

  const loadHistory = async (targetAreaId: number) => {
    try {
      const items = await cropsService.listCropChecksForArea(targetAreaId);
      setHistory(items);
    } catch {
      setHistory([]);
    }
  };

  useEffect(() => {
    void loadCrops();
  }, []);

  useEffect(() => {
    setCheckResult(null);
    if (areaId) {
      void loadHistory(areaId);
    }
  }, [areaId]);

  const openCreateForm = () => {
    setFormMode('create');
    setCropLabel('');
    setPhMin('5.5');
    setPhMax('7.0');
    setNMin('3.5');
    setPMin('10.0');
    setKMin('150.0');
    setSourceRef('Input Pengguna / Pakar');
  };

  const openEditForm = () => {
    const current = crops.find((c) => c.crop_key === selectedCropKey);
    if (!current) return;
    setFormMode('edit');
    setCropLabel(current.crop_label);
    setPhMin(String(current.ph_s1_min));
    setPhMax(String(current.ph_s1_max));
    setNMin(String(current.n_s1_min));
    setPMin(String(current.p_s1_min));
    setKMin(String(current.k_s1_min));
    setSourceRef(current.source_reference);
  };

  const handleSaveCrop = async (e: React.FormEvent) => {
    e.preventDefault();
    setIsSavingCrop(true);
    try {
      const payload = {
        crop_label: cropLabel.trim(),
        ph_s1_min: Number(phMin),
        ph_s1_max: Number(phMax),
        n_s1_min: Number(nMin),
        p_s1_min: Number(pMin),
        k_s1_min: Number(kMin),
        source_reference: sourceRef.trim() || 'Input Pengguna / Pakar',
      };

      if (formMode === 'create') {
        const created = await cropsService.createCrop(payload);
        showToast(`Komoditas "${created.crop_label}" berhasil ditambahkan ke Knowledge Base!`, 'success');
        await loadCrops();
        setSelectedCropKey(created.crop_key);
      } else if (formMode === 'edit') {
        const updated = await cropsService.updateCrop(selectedCropKey, payload);
        showToast(`Kriteria "${updated.crop_label}" berhasil diperbarui!`, 'success');
        await loadCrops();
      }
      setFormMode('none');
      onCropCatalogUpdated?.();
    } catch (err) {
      console.error('Failed to save crop:', err);
      showToast('Gagal menyimpan komoditas. Pastikan data valid dan Anda sudah login.', 'error');
    } finally {
      setIsSavingCrop(false);
    }
  };

  const handleCheckCrop = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!areaId || !selectedCropKey) return;
    setIsChecking(true);
    try {
      const result = await cropsService.checkCropForArea(areaId, selectedCropKey, userNote);
      setCheckResult(result);
      setUserNote('');
      await loadHistory(areaId);
      showToast('Evaluasi 2 arah AI selesai!', 'success');
    } catch (err) {
      console.error('Failed to run 2-way crop check:', err);
      showToast('Gagal mengevaluasi komoditas. Pastikan Anda sudah login.', 'error');
    } finally {
      setIsChecking(false);
    }
  };

  if (!areaId) return null;

  return (
    <div className="bg-surface-container-lowest border border-primary/25 rounded-xl p-3.5 space-y-3 shadow-xs">
      <div className="flex items-center justify-between gap-2">
        <div className="flex items-center gap-2">
          <span className="p-1.5 rounded-lg bg-primary/10 text-primary">
            <ChatBubbleLeftRightIcon className="w-4 h-4" />
          </span>
          <div>
            <h4 className="text-xs font-bold text-on-surface">
              {isExpert ? 'Cek & Kelola Jenis Tanaman' : 'Cek Kecocokan Jenis Tanaman'}
            </h4>
            <p className="text-[10px] text-on-surface-variant">
              {isExpert
                ? 'Pilih tanaman untuk dicek, atau tambah/edit syarat di Knowledge Base'
                : 'Pilih jenis tanaman dari katalog untuk mengecek kecocokannya di lahan ini'}
            </p>
          </div>
        </div>
      </div>

      {/* Form Tanya / Simulasi ke AI */}
      <form onSubmit={handleCheckCrop} className="space-y-2.5">
        <div className="flex items-center gap-1.5">
          <select
            value={selectedCropKey}
            onChange={(e) => setSelectedCropKey(e.target.value)}
            className="flex-1 text-xs rounded-lg border border-outline-variant bg-white px-2.5 py-1.5 text-on-surface focus:outline-none focus:border-primary"
          >
            {crops.map((c) => (
              <option key={c.crop_key} value={c.crop_key}>
                {c.crop_label}
              </option>
            ))}
          </select>
          {isExpert && (
            <>
              <button
                type="button"
                onClick={openCreateForm}
                title="Tambah komoditas baru (Khusus Pakar/Admin)"
                className="p-1.5 rounded-lg border border-primary/30 text-primary hover:bg-primary/10 transition-colors"
              >
                <PlusCircleIcon className="w-4 h-4" />
              </button>
              <button
                type="button"
                onClick={openEditForm}
                title="Edit kriteria komoditas terpilih (Khusus Pakar/Admin)"
                className="p-1.5 rounded-lg border border-outline-variant text-on-surface-variant hover:text-primary hover:bg-surface-dim transition-colors"
              >
                <PencilSquareIcon className="w-4 h-4" />
              </button>
            </>
          )}
        </div>

        <input
          type="text"
          value={userNote}
          onChange={(e) => setUserNote(e.target.value)}
          placeholder="Catatan Anda (opsional, mis. Rencana tanam musim hujan)..."
          className="w-full text-xs rounded-lg border border-outline-variant bg-white px-2.5 py-1.5 text-on-surface focus:outline-none focus:border-primary"
        />

        <button
          type="submit"
          disabled={isChecking || !selectedCropKey}
          className="w-full inline-flex items-center justify-center gap-1.5 px-3 py-1.5 rounded-lg bg-primary text-white text-xs font-semibold hover:bg-primary/90 disabled:opacity-50 transition-all cursor-pointer"
        >
          <PaperAirplaneIcon className="w-3.5 h-3.5" />
          <span>{isChecking ? 'Sedang Mengecek...' : 'Cek Kecocokan Tanaman Ini'}</span>
        </button>
      </form>

      {/* Form Tambah / Edit Komoditas (Khusus Pakar/Admin) */}
      {isExpert && formMode !== 'none' && (
        <form
          onSubmit={handleSaveCrop}
          className="p-3 rounded-xl bg-surface-container-low border border-outline-variant/60 space-y-2.5"
        >
          <div className="flex items-center justify-between">
            <span className="text-[11px] font-bold text-on-surface">
              {formMode === 'create' ? '+ Tambah Komoditas Baru' : 'Edit Syarat Ideal (S1)'}
            </span>
            <button
              type="button"
              onClick={() => setFormMode('none')}
              className="text-[10px] text-on-surface-variant hover:text-error"
            >
              Tutup
            </button>
          </div>

          <div className="grid grid-cols-2 gap-2 text-[11px]">
            <div className="col-span-2">
              <label className="block font-medium text-on-surface-variant mb-0.5">
                Nama Komoditas
              </label>
              <input
                type="text"
                required
                value={cropLabel}
                onChange={(e) => setCropLabel(e.target.value)}
                placeholder="mis. Padi Sawah, Cabai Merah"
                className="w-full rounded-lg border border-outline-variant bg-white px-2 py-1 text-xs"
              />
            </div>

            <div>
              <label className="block font-medium text-on-surface-variant mb-0.5">pH Min (S1)</label>
              <input
                type="number"
                step="0.1"
                required
                value={phMin}
                onChange={(e) => setPhMin(e.target.value)}
                className="w-full rounded-lg border border-outline-variant bg-white px-2 py-1 text-xs"
              />
            </div>
            <div>
              <label className="block font-medium text-on-surface-variant mb-0.5">pH Max (S1)</label>
              <input
                type="number"
                step="0.1"
                required
                value={phMax}
                onChange={(e) => setPhMax(e.target.value)}
                className="w-full rounded-lg border border-outline-variant bg-white px-2 py-1 text-xs"
              />
            </div>

            <div>
              <label className="block font-medium text-on-surface-variant mb-0.5">N Min (S1)</label>
              <input
                type="number"
                step="0.1"
                required
                value={nMin}
                onChange={(e) => setNMin(e.target.value)}
                className="w-full rounded-lg border border-outline-variant bg-white px-2 py-1 text-xs"
              />
            </div>
            <div>
              <label className="block font-medium text-on-surface-variant mb-0.5">P Min (S1)</label>
              <input
                type="number"
                step="0.1"
                required
                value={pMin}
                onChange={(e) => setPMin(e.target.value)}
                className="w-full rounded-lg border border-outline-variant bg-white px-2 py-1 text-xs"
              />
            </div>

            <div>
              <label className="block font-medium text-on-surface-variant mb-0.5">K Min (S1)</label>
              <input
                type="number"
                step="1"
                required
                value={kMin}
                onChange={(e) => setKMin(e.target.value)}
                className="w-full rounded-lg border border-outline-variant bg-white px-2 py-1 text-xs"
              />
            </div>
            <div>
              <label className="block font-medium text-on-surface-variant mb-0.5">Referensi</label>
              <input
                type="text"
                required
                value={sourceRef}
                onChange={(e) => setSourceRef(e.target.value)}
                className="w-full rounded-lg border border-outline-variant bg-white px-2 py-1 text-xs"
              />
            </div>
          </div>

          <button
            type="submit"
            disabled={isSavingCrop}
            className="w-full py-1.5 rounded-lg bg-primary text-white text-xs font-semibold hover:bg-primary/90 disabled:opacity-50"
          >
            {isSavingCrop ? 'Menyimpan...' : 'Simpan ke Knowledge Base'}
          </button>
        </form>
      )}

      {/* Hasil Respon AI 2 Arah */}
      {checkResult && (
        <div className="p-3 rounded-xl bg-emerald-50/70 border border-emerald-200 space-y-2 text-[11px]">
          <div className="flex items-center justify-between gap-2">
            <span className="font-bold text-emerald-950">
              Hasil AI untuk {checkResult.crop_label}
            </span>
            <span className="px-2 py-0.5 rounded-full font-bold bg-white border border-emerald-300 text-emerald-800">
              {checkResult.suitability_class} ({checkResult.suitability_label})
            </span>
          </div>

          <p className="text-emerald-900 leading-relaxed">{checkResult.ai_response}</p>

          <div className="space-y-1 pt-1">
            <span className="font-semibold text-emerald-950 block">Perbandingan Tanah Anda vs Kebutuhan Tanaman:</span>
            {checkResult.nutrient_gaps.map((g) => (
              <div
                key={g.param}
                className="flex items-start gap-1.5 bg-white/80 rounded-lg p-1.5 border border-emerald-100"
              >
                {g.status === 'optimal' ? (
                  <CheckCircleIcon className="w-3.5 h-3.5 text-emerald-600 shrink-0 mt-0.5" />
                ) : (
                  <ExclamationCircleIcon className="w-3.5 h-3.5 text-amber-600 shrink-0 mt-0.5" />
                )}
                <div>
                  <span className="font-semibold text-on-surface">
                    {g.label} (Lahan: {g.current_value ?? 'N/A'} | Ideal: {g.target_s1}):
                  </span>{' '}
                  <span className="text-on-surface-variant">{g.gap_note}</span>
                </div>
              </div>
            ))}
          </div>

          {checkResult.action_suggestions.length > 0 && (
            <div className="pt-1 space-y-1">
              <span className="font-semibold text-emerald-950 block">Saran Perbaikan Tanah:</span>
              <ul className="list-disc pl-4 space-y-0.5 text-emerald-900">
                {checkResult.action_suggestions.map((s, idx) => (
                  <li key={idx}>{s}</li>
                ))}
              </ul>
            </div>
          )}

          <p className="text-[10px] text-emerald-800/80 italic pt-1">
            Sumber kriteria: {checkResult.source_reference}
          </p>
        </div>
      )}

      {/* Riwayat Interaksi Terbaru */}
      {history.length > 0 && !checkResult && (
        <div className="pt-1 border-t border-outline-variant/40 space-y-1">
          <span className="text-[10px] font-semibold text-on-surface-variant uppercase tracking-wider">
            Riwayat Uji Komoditas Terakhir
          </span>
          <div className="text-[11px] text-on-surface-variant bg-surface-container-low rounded-lg p-2">
            <span className="font-semibold text-on-surface">{history[0].crop_label}</span> ({history[0].suitability_class}) — {history[0].ai_response}
          </div>
        </div>
      )}
    </div>
  );
};
