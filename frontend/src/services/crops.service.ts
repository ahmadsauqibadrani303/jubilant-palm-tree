import { apiClient } from './axios';
import type {
  CropCheckResponse,
  CropCriteriaCreate,
  CropCriteriaRead,
  CropCriteriaUpdate,
  CropInteractionRead,
} from '../types/api.types';

export const cropsService = {
  listCrops: async (): Promise<CropCriteriaRead[]> => {
    const response = await apiClient.get<CropCriteriaRead[]>('/api/v1/crops');
    return response.data;
  },

  createCrop: async (payload: CropCriteriaCreate): Promise<CropCriteriaRead> => {
    const response = await apiClient.post<CropCriteriaRead>('/api/v1/crops', payload);
    return response.data;
  },

  updateCrop: async (cropKey: string, payload: CropCriteriaUpdate): Promise<CropCriteriaRead> => {
    const response = await apiClient.patch<CropCriteriaRead>(`/api/v1/crops/${cropKey}`, payload);
    return response.data;
  },

  checkCropForArea: async (
    areaId: number,
    cropKey: string,
    userNote?: string
  ): Promise<CropCheckResponse> => {
    const response = await apiClient.post<CropCheckResponse>(
      `/api/v1/hara/areas/${areaId}/crop-check`,
      {
        crop_key: cropKey,
        user_note: userNote?.trim() || undefined,
      }
    );
    return response.data;
  },

  listCropChecksForArea: async (areaId: number): Promise<CropInteractionRead[]> => {
    const response = await apiClient.get<CropInteractionRead[]>(
      `/api/v1/hara/areas/${areaId}/crop-checks`
    );
    return response.data;
  },
};
