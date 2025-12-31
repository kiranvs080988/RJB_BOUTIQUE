import { useState, useEffect } from "react";
import { useParams, useNavigate } from "react-router-dom";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { Button } from "@/components/ui/button";
import { Input } from "@/components/ui/input";
import { Label } from "@/components/ui/label";
import { Textarea } from "@/components/ui/textarea";
import { Select, SelectContent, SelectItem, SelectTrigger, SelectValue } from "@/components/ui/select";
import { IndianRupee, Calendar, User, FileText, Save, ArrowLeft, Upload, X, Image, ExternalLink, Trash2, History } from "lucide-react";
import Header from "@/components/layout/Header";
import Footer from "@/components/layout/Footer";
import { apiService, WorkOrder, Client } from "@/services/api";
import { useToast } from "@/hooks/use-toast";
import { Tabs, TabsContent, TabsList, TabsTrigger } from "@/components/ui/tabs";

const EditOrder = () => {
  const { id } = useParams<{ id: string }>();
  const navigate = useNavigate();
  const { toast } = useToast();
  
  const [loading, setLoading] = useState(true);
  const [saving, setSaving] = useState(false);
  const [clients, setClients] = useState<Client[]>([]);
  const [currentOrder, setCurrentOrder] = useState<WorkOrder | null>(null);
  const [uploadingImage, setUploadingImage] = useState(false);
  const [selectedImage, setSelectedImage] = useState<File | null>(null);
  const [imagePreview, setImagePreview] = useState<string>("");
  const [uploadedImagePath, setUploadedImagePath] = useState<string>("");
  const [formData, setFormData] = useState({
    client_id: "",
    expected_delivery_date: "",
    description: "",
    notes: "",
    status: "Order Placed",
    total: "",
    paid: "",
    due_cleared: false
  });

  const statusOptions = [
    "Order Placed",
    "Started", 
    "Finished",
    "Delivered - Fully Paid",
    "Delivered – Payment Pending"
  ];

  useEffect(() => {
    fetchOrderAndClients();
  }, [id]);

  // Effect to handle automatic updates when status changes to "Delivered - Fully Paid"
  useEffect(() => {
    if (formData.status === "Delivered - Fully Paid") {
      setFormData(prev => ({
        ...prev,
        due_cleared: true
      }));
    }
  }, [formData.status]);

  const fetchOrderAndClients = async () => {
    try {
      setLoading(true);
      
      // Fetch clients and order data in parallel
      const [clientsData, orderData] = await Promise.all([
        apiService.getAllClients(),
        apiService.getWorkOrder(parseInt(id!))
      ]);
      
      setClients(clientsData);
      setCurrentOrder(orderData);
      
      // Initialize image state with existing image
      if (orderData.image_path) {
        setUploadedImagePath(orderData.image_path);
      }
      
      // Populate form with existing order data
      setFormData({
        client_id: orderData.client_id?.toString() || "",
        expected_delivery_date: orderData.expected_delivery_date ? 
          new Date(orderData.expected_delivery_date).toISOString().split('T')[0] : "",
        description: orderData.description || "",
        notes: orderData.notes || "",
        status: orderData.status || "Order Placed",
        total: orderData.total?.toString() || "",
        paid: orderData.paid?.toString() || "",
        due_cleared: orderData.due_cleared || false
      });
      
    } catch (error) {
      toast({
        title: "Error",
        description: "Failed to load order details",
        variant: "destructive",
      });
      navigate("/orders");
    } finally {
      setLoading(false);
    }
  };

  const handleInputChange = (field: string, value: string | boolean) => {
    setFormData(prev => ({
      ...prev,
      [field]: value
    }));
  };

  const handleImageSelect = (e: React.ChangeEvent<HTMLInputElement>) => {
    const file = e.target.files?.[0];
    if (!file) return;

    // Validate file type
    const allowedTypes = ['image/jpeg', 'image/jpg', 'image/png'];
    if (!allowedTypes.includes(file.type)) {
      toast({
        title: "Error",
        description: "Please select a JPG, JPEG, or PNG image file",
        variant: "destructive",
      });
      return;
    }

    // Validate file size (10MB)
    const maxSize = 10 * 1024 * 1024;
    if (file.size > maxSize) {
      toast({
        title: "Error",
        description: "Image size must be less than 10MB",
        variant: "destructive",
      });
      return;
    }

    setSelectedImage(file);
    
    // Create preview
    const reader = new FileReader();
    reader.onload = (e) => {
      setImagePreview(e.target?.result as string);
    };
    reader.readAsDataURL(file);
  };

  const handleImageUpload = async () => {
    if (!selectedImage) return;

    try {
      setUploadingImage(true);
      const result = await apiService.uploadImage(selectedImage);
      setUploadedImagePath(result.image_path);
      
      // Update the order with new image path
      await apiService.updateWorkOrder(parseInt(id!), { image_path: result.image_path });
      
      toast({
        title: "Success",
        description: "Image uploaded and order updated successfully",
      });
      
      // Clear selected image and preview
      setSelectedImage(null);
      setImagePreview("");
    } catch (error) {
      console.error('Error uploading image:', error);
      toast({
        title: "Error",
        description: "Failed to upload image. Please try again.",
        variant: "destructive",
      });
    } finally {
      setUploadingImage(false);
    }
  };

  const handleRemoveImage = async () => {
    if (!uploadedImagePath) return;

    try {
      // Update order to remove image path
      await apiService.updateWorkOrder(parseInt(id!), { image_path: null });
      
      setUploadedImagePath("");
      setSelectedImage(null);
      setImagePreview("");
      
      toast({
        title: "Success",
        description: "Image removed successfully",
      });
    } catch (error) {
      console.error('Error removing image:', error);
      toast({
        title: "Error",
        description: "Failed to remove image. Please try again.",
        variant: "destructive",
      });
    }
  };

  const handleCancelImageSelection = () => {
    setSelectedImage(null);
    setImagePreview("");
  };

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    
    // Validation
    if (!formData.client_id || !formData.expected_delivery_date || !formData.description) {
      toast({
        title: "Validation Error",
        description: "Please fill in all required fields",
        variant: "destructive",
      });
      return;
    }

    try {
      setSaving(true);
      
      const updateData = {
        expected_delivery_date: formData.expected_delivery_date,
        description: formData.description,
        notes: formData.notes,
        status: formData.status as any,
        total: formData.total ? parseFloat(formData.total) : 0,
        paid: formData.paid ? parseFloat(formData.paid) : 0,
        due_cleared: formData.due_cleared
      };

      await apiService.updateWorkOrder(parseInt(id!), updateData);
      
      toast({
        title: "Success",
        description: `Work order #${id} updated successfully`,
      });
      
      navigate("/orders");
      
    } catch (error) {
      toast({
        title: "Error",
        description: "Failed to update work order",
        variant: "destructive",
      });
    } finally {
      setSaving(false);
    }
  };

  if (loading) {
    return (
      <div className="min-h-screen bg-background">
        <Header />
        <main className="container mx-auto px-4 py-8">
          <div className="flex items-center justify-center h-64">
            <div className="text-center">
              <div className="animate-spin rounded-full h-12 w-12 border-b-2 border-primary mx-auto"></div>
              <p className="mt-4 text-muted-foreground">Loading order details...</p>
            </div>
          </div>
        </main>
        <Footer />
      </div>
    );
  }

  return (
    <div className="min-h-screen bg-background">
      <Header />
      
      <main className="container mx-auto px-4 py-8">
        {/* Page Header */}
        <div className="flex items-center gap-4 mb-8">
          <Button
            variant="outline"
            onClick={() => navigate("/orders")}
            className="flex items-center gap-2"
          >
            <ArrowLeft className="w-4 h-4" />
            Back to Orders
          </Button>
          <div>
            <h1 className="text-4xl md:text-5xl font-display font-semibold">
              Edit Order
              <span className="text-gradient"> #{id}</span>
            </h1>
            <p className="text-lg text-muted-foreground mt-2">
              Update work order details and billing information
            </p>
          </div>
        </div>

        <Tabs defaultValue="details" className="max-w-4xl">
          <TabsList>
            <TabsTrigger value="details">Order Details</TabsTrigger>
            <TabsTrigger value="history">Payment History</TabsTrigger>
          </TabsList>
          <TabsContent value="details">
            <form onSubmit={handleSubmit} className="grid gap-8 mt-4">
              {/* Client Information */}
              <Card className="border-0 shadow-soft">
                <CardHeader>
                  <CardTitle className="flex items-center gap-2">
                    <User className="w-5 h-5" />
                    Client Information
                  </CardTitle>
                </CardHeader>
                <CardContent className="space-y-4">
                  <div>
                    <Label htmlFor="client_id">Select Client *</Label>
                    <Select value={formData.client_id} onValueChange={(value) => handleInputChange("client_id", value)}>
                      <SelectTrigger>
                        <SelectValue placeholder="Choose a client" />
                      </SelectTrigger>
                      <SelectContent>
                        {clients.map((client) => (
                          <SelectItem key={client.id} value={client.id!.toString()}>
                            {client.name} - {client.mobile_number}
                          </SelectItem>
                        ))}
                      </SelectContent>
                    </Select>
                  </div>
                </CardContent>
              </Card>

              {/* Order Details */}
              <Card className="border-0 shadow-soft">
                <CardHeader>
                  <CardTitle className="flex items-center gap-2">
                    <FileText className="w-5 h-5" />
                    Order Details
                  </CardTitle>
                </CardHeader>
                <CardContent className="space-y-4">
                  <div>
                    <Label htmlFor="expected_delivery_date">Expected Delivery Date *</Label>
                    <div className="relative">
                      <Calendar className="absolute left-3 top-1/2 transform -translate-y-1/2 text-muted-foreground h-4 w-4" />
                      <Input
                        id="expected_delivery_date"
                        type="date"
                        value={formData.expected_delivery_date}
                        onChange={(e) => handleInputChange("expected_delivery_date", e.target.value)}
                        className="pl-10"
                        required
                      />
                    </div>
                  </div>

                  <div>
                    <Label htmlFor="description">Work Description *</Label>
                    <Textarea
                      id="description"
                      placeholder="Describe the work to be done..."
                      value={formData.description}
                      onChange={(e) => handleInputChange("description", e.target.value)}
                      className="min-h-[100px]"
                      required
                    />
                  </div>

                  <div>
                    <Label htmlFor="notes">Additional Notes</Label>
                    <Textarea
                      id="notes"
                      placeholder="Any special instructions or notes..."
                      value={formData.notes}
                      onChange={(e) => handleInputChange("notes", e.target.value)}
                      className="min-h-[80px]"
                    />
                  </div>

                  <div>
                    <Label htmlFor="status">Order Status</Label>
                    <Select value={formData.status} onValueChange={(value) => handleInputChange("status", value)}>
                      <SelectTrigger>
                        <SelectValue />
                      </SelectTrigger>
                      <SelectContent>
                        {statusOptions.map((status) => (
                          <SelectItem key={status} value={status}>
                            {status}
                          </SelectItem>
                        ))}
                      </SelectContent>
                    </Select>
                  </div>

                  {/* Image Upload Section */}
                  <div className="space-y-2">
                    <Label htmlFor="image">Order Image</Label>
                    
                    {/* Current Image Display */}
                    {uploadedImagePath && !imagePreview && (
                      <div className="space-y-3">
                        <div className="flex items-center gap-3 p-3 bg-muted/50 rounded-lg">
                          <Image className="w-5 h-5 text-muted-foreground" />
                          <span className="text-sm font-medium">Current Image</span>
                          <div className="flex gap-2 ml-auto">
                            <Button
                              type="button"
                              variant="outline"
                              size="sm"
                              onClick={() => window.open(apiService.getImageUrl(uploadedImagePath), '_blank')}
                              className="flex items-center gap-1"
                            >
                              <ExternalLink className="w-3 h-3" />
                              View
                            </Button>
                            <Button
                              type="button"
                              variant="outline"
                              size="sm"
                              onClick={handleRemoveImage}
                              className="flex items-center gap-1 text-destructive hover:bg-destructive hover:text-destructive-foreground"
                            >
                              <Trash2 className="w-3 h-3" />
                              Remove
                            </Button>
                          </div>
                        </div>
                      </div>
                    )}

                    {/* New Image Selection */}
                    {!imagePreview && (
                      <div className="border-2 border-dashed border-gray-300 rounded-lg p-6 text-center">
                        <Image className="mx-auto h-12 w-12 text-gray-400" />
                        <div className="mt-4">
                          <Label htmlFor="image-upload" className="cursor-pointer">
                            <span className="mt-2 block text-sm font-medium text-gray-900">
                              {uploadedImagePath ? "Replace image" : "Upload an image"}
                            </span>
                            <span className="mt-1 block text-xs text-gray-500">
                              JPG, JPEG, PNG up to 10MB
                            </span>
                          </Label>
                          <Input
                            id="image-upload"
                            type="file"
                            accept="image/jpeg,image/jpg,image/png"
                            onChange={handleImageSelect}
                            className="hidden"
                          />
                        </div>
                      </div>
                    )}

                    {/* Image Preview and Upload */}
                    {imagePreview && (
                      <div className="space-y-4">
                        <div className="relative">
                          <img
                            src={imagePreview}
                            alt="Order preview"
                            className="w-full max-w-md h-48 object-cover rounded-lg border"
                          />
                          <Button
                            type="button"
                            variant="destructive"
                            size="sm"
                            className="absolute top-2 right-2"
                            onClick={handleCancelImageSelection}
                          >
                            <X className="w-4 h-4" />
                          </Button>
                        </div>
                        
                        <div className="flex gap-2">
                          <Button
                            type="button"
                            onClick={handleImageUpload}
                            disabled={uploadingImage}
                            className="flex items-center gap-2"
                          >
                            <Upload className="w-4 h-4" />
                            {uploadingImage ? "Uploading..." : (uploadedImagePath ? "Replace Image" : "Upload Image")}
                          </Button>
                          <Button
                            type="button"
                            variant="outline"
                            onClick={handleCancelImageSelection}
                            disabled={uploadingImage}
                          >
                            Cancel
                          </Button>
                        </div>
                      </div>
                    )}
                  </div>
                </CardContent>
              </Card>

              {/* Billing Information */}
              <Card className="border-0 shadow-soft">
                <CardHeader>
                  <CardTitle className="flex items-center gap-2">
                    <IndianRupee className="w-5 h-5" />
                    Billing Information (INR ₹)
                  </CardTitle>
                </CardHeader>
                <CardContent className="space-y-4">
                  <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
                    <div>
                      <Label htmlFor="paid">Paid Amount (₹)</Label>
                      <div className="relative">
                        <IndianRupee className="absolute left-3 top-1/2 transform -translate-y-1/2 text-muted-foreground h-4 w-4" />
                        <Input
                          id="paid"
                          type="number"
                          step="1"
                          min="0"
                          placeholder="0"
                          value={formData.paid}
                          onChange={(e) => handleInputChange("paid", e.target.value)}
                          className="pl-10"
                        />
                      </div>
                    </div>

                    <div>
                      <Label htmlFor="total">Total Amount (₹)</Label>
                      <div className="relative">
                        <IndianRupee className="absolute left-3 top-1/2 transform -translate-y-1/2 text-muted-foreground h-4 w-4" />
                        <Input
                          id="total"
                          type="number"
                          step="1"
                          min="0"
                          placeholder="0"
                          value={formData.total}
                          onChange={(e) => handleInputChange("total", e.target.value)}
                          className="pl-10"
                        />
                      </div>
                    </div>

                    <div className="flex items-center space-x-2">
                      <Button
                        type="button"
                        onClick={() => handleInputChange("due_cleared", !formData.due_cleared)}
                        variant={"outline"}
                      >
                        {formData.due_cleared ? "Payment Cleared" : "Mark as Fully Paid"}
                      </Button>
                    </div>
                  </div>
                </CardContent>
              </Card>

              {/* Action Buttons */}
              <div className="flex gap-4">
                <Button
                  type="submit"
                  variant="luxury"
                  size="lg"
                  disabled={saving}
                  className="flex items-center gap-2"
                >
                  <Save className="w-5 h-5" />
                  {saving ? "Updating..." : "Update Order"}
                </Button>
                
                <Button
                  type="button"
                  variant="outline"
                  size="lg"
                  onClick={() => navigate("/orders")}
                  disabled={saving}
                >
                  Cancel
                </Button>
              </div>
            </form>
          </TabsContent>
          <TabsContent value="history">
            <Card className="border-0 shadow-soft">
              <CardHeader>
                <CardTitle className="flex items-center gap-2">
                  <History className="w-5 h-5" />
                  Payment History
                </CardTitle>
              </CardHeader>
              <CardContent>
                {currentOrder?.payment_history && currentOrder.payment_history.length > 0 ? (
                  <ul className="space-y-2">
                    {currentOrder.payment_history.map((entry) => (
                      <li key={entry.id} className="text-sm text-muted-foreground">
                        {entry.note}
                      </li>
                    ))}
                  </ul>
                ) : (
                  <p className="text-sm text-muted-foreground">No payment history found.</p>
                )}
              </CardContent>
            </Card>
          </TabsContent>
        </Tabs>
      </main>

      <Footer />
    </div>
  );
};

export default EditOrder;
